import time
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from pyqt6_app.analytics_widget import AnalyticsWidget
from pyqt6_app.therapist_plan_widget import TherapistPlanWidget
from pyqt6_app.vr_viewport import VR3DViewportWidget
from ros2_bridge.vr_ros2_node import VRROS2Bridge
from therapy.config.app_config import APP_TITLE
from therapy.controller import PatientController, SessionController
from therapy.models import Achievement, ExerciseResult, Patient, SessionReport, Therapist, VRExercise
from therapy.services.pdf_report import generate_patient_report
from therapy.services.progress_prediction import analyze_trends


class TherapyMainWindow(QMainWindow):
    """PyQt6 Therapist Dashboard & ROS 2 VR Control Center."""

    def __init__(self, ros2_bridge: VRROS2Bridge):
        super().__init__()
        self.ros2_bridge = ros2_bridge
        self.setWindowTitle(f"{APP_TITLE} (Django + PyQt6 + ROS 2)")
        self.resize(1220, 780)

        self.patients: list[Patient] = []
        self.exercises: list[VRExercise] = []
        self.session_start_ts = 0.0

        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)

        root_layout.addWidget(self._build_header())
        self.tabs = QTabWidget()
        root_layout.addWidget(self.tabs, 1)
        root_layout.addWidget(self._build_footer())

        self._build_vr_tab()
        self._build_patients_tab()
        self.analytics_widget = AnalyticsWidget()
        self.tabs.addTab(self.analytics_widget, "3. Progress Analytics & Trends")
        self._build_reports_tab()

        self._apply_qss()
        self._load_initial_data()

    def _build_header(self) -> QWidget:
        header = QWidget()
        header.setObjectName("headerBox")
        layout = QVBoxLayout(header)

        top_row = QHBoxLayout()
        title = QLabel(APP_TITLE)
        title.setObjectName("appTitle")
        ros_badge = QLabel(f"ROS 2: {self.ros2_bridge.status_text}")
        ros_badge.setObjectName("rosBadge")
        top_row.addWidget(title)
        top_row.addStretch()
        top_row.addWidget(ros_badge)
        layout.addLayout(top_row)

        sel_row = QHBoxLayout()
        lbl = QLabel("Active Patient:")
        lbl.setStyleSheet("color: #e2e8f0;")
        self.patient_combo = QComboBox()
        self.patient_combo.setMinimumWidth(280)
        self.patient_combo.currentIndexChanged.connect(self._refresh_patient_views)

        self.stats_label = QLabel()
        self.stats_label.setObjectName("statsPill")
        sel_row.addWidget(lbl)
        sel_row.addWidget(self.patient_combo)
        sel_row.addWidget(self.stats_label)
        sel_row.addStretch()
        layout.addLayout(sel_row)
        return header

    def _build_vr_tab(self):
        tab = QWidget()
        layout = QHBoxLayout(tab)

        left = QWidget()
        left.setMaximumWidth(370)
        l_layout = QVBoxLayout(left)

        l_layout.addWidget(QLabel("Select VR Rehabilitation Activity:"))
        self.ex_combo = QComboBox()
        l_layout.addWidget(self.ex_combo)

        diff_row = QHBoxLayout()
        diff_row.addWidget(QLabel("Difficulty (1-5):"))
        self.diff_spin = QSpinBox()
        self.diff_spin.setRange(1, 5)
        self.diff_spin.setValue(2)
        diff_row.addWidget(self.diff_spin)
        diff_row.addStretch()
        l_layout.addLayout(diff_row)

        self.auto_sim_check = QCheckBox("Auto-Simulate Patient Motion (when ROS 2 hardware idle)")
        self.auto_sim_check.setChecked(True)
        self.auto_sim_check.toggled.connect(lambda c: self.vr_viewport.set_auto_simulate(c))
        l_layout.addWidget(self.auto_sim_check)

        btn_row = QHBoxLayout()
        self.start_btn = QPushButton("Start VR Session")
        self.start_btn.setObjectName("primaryBtn")
        self.stop_btn = QPushButton("Finish & Analyze")
        self.stop_btn.setObjectName("successBtn")
        self.stop_btn.setEnabled(False)
        self.start_btn.clicked.connect(self._start_vr_session)
        self.stop_btn.clicked.connect(self._finish_vr_session)
        btn_row.addWidget(self.start_btn)
        btn_row.addWidget(self.stop_btn)
        l_layout.addLayout(btn_row)

        self.hud_label = QLabel("Ready to start VR rehabilitation session.")
        self.hud_label.setWordWrap(True)
        self.hud_label.setObjectName("hudLabel")
        l_layout.addWidget(self.hud_label)

        l_layout.addWidget(QLabel("Post-Session Analysis & Adaptive Feedback:"))
        self.summary_text = QTextEdit()
        self.summary_text.setReadOnly(True)
        l_layout.addWidget(self.summary_text, 1)

        self.vr_viewport = VR3DViewportWidget(self.ros2_bridge)
        layout.addWidget(left)
        layout.addWidget(self.vr_viewport, 1)
        self.tabs.addTab(tab, "1. VR Therapy & 3D Viewport (ROS 2)")

    def _build_patients_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        form_group = QGroupBox("Register New Patient")
        grid = QGridLayout(form_group)
        self.p_name = QLineEdit()
        self.p_age = QSpinBox()
        self.p_age.setRange(3, 85)
        self.p_age.setValue(10)
        self.p_cp = QLineEdit()
        self.p_limb = QLineEdit()
        self.p_goal = QLineEdit()
        self.p_access = QLineEdit()

        grid.addWidget(QLabel("Full Name:"), 0, 0)
        grid.addWidget(self.p_name, 0, 1)
        grid.addWidget(QLabel("Age:"), 0, 2)
        grid.addWidget(self.p_age, 0, 3)
        grid.addWidget(QLabel("CP Classification:"), 1, 0)
        grid.addWidget(self.p_cp, 1, 1)
        grid.addWidget(QLabel("Affected Limb:"), 1, 2)
        grid.addWidget(self.p_limb, 1, 3)
        grid.addWidget(QLabel("Rehab Goal:"), 2, 0)
        grid.addWidget(self.p_goal, 2, 1)
        grid.addWidget(QLabel("Accessibility:"), 2, 2)
        grid.addWidget(self.p_access, 2, 3)

        reg_btn = QPushButton("Register Patient")
        reg_btn.setObjectName("primaryBtn")
        reg_btn.clicked.connect(self._register_patient)
        grid.addWidget(reg_btn, 3, 0)

        self.plan_widget = TherapistPlanWidget()
        layout.addWidget(form_group)
        layout.addWidget(self.plan_widget)
        layout.addStretch()
        self.tabs.addTab(tab, "2. Patient Profiles & Plans")

    def _build_reports_tab(self):
        tab = QWidget()
        layout = QHBoxLayout(tab)

        left_box = QGroupBox("Unlocked Achievements & Badges")
        left_layout = QVBoxLayout(left_box)
        self.badges_list = QListWidget()
        left_layout.addWidget(self.badges_list)

        right_box = QGroupBox("Generated Rehabilitation Reports")
        right_layout = QVBoxLayout(right_box)
        gen_row = QHBoxLayout()
        gen_btn = QPushButton("Generate PDF Rehabilitation Report")
        gen_btn.setObjectName("primaryBtn")
        gen_btn.clicked.connect(self._generate_report)
        self.report_status_label = QLabel()
        gen_row.addWidget(gen_btn)
        gen_row.addWidget(self.report_status_label, 1)
        self.reports_list = QListWidget()
        right_layout.addLayout(gen_row)
        right_layout.addWidget(self.reports_list)

        layout.addWidget(left_box, 1)
        layout.addWidget(right_box, 1)
        self.tabs.addTab(tab, "4. Gamification & PDF Reports")

    def _build_footer(self) -> QLabel:
        footer = QLabel(
            "Clinical Notice: Supervised research & training system only. "
            "Exercises, difficulty, and targets must be configured by qualified rehabilitation professionals."
        )
        footer.setStyleSheet("color: #64748b; font-style: italic; padding: 6px 14px; font-size: 11px;")
        return footer

    def _apply_qss(self):
        self.setStyleSheet("""
            QWidget#headerBox { background-color: #0f172a; padding: 12px; }
            QLabel#appTitle { color: #f8fafc; font-size: 17px; font-weight: bold; }
            QLabel#rosBadge { background-color: #1e293b; color: #38bdf8; padding: 5px 10px; border-radius: 6px; }
            QLabel#statsPill { background-color: #0e7490; color: white; padding: 4px 12px; border-radius: 12px; font-weight: bold; }
            QLabel#hudLabel { background-color: #e0f2fe; color: #0c4a6e; padding: 8px; border-radius: 6px; font-weight: bold; }
            QPushButton#primaryBtn { background-color: #0284c7; color: white; font-weight: bold; padding: 6px 14px; border-radius: 6px; }
            QPushButton#successBtn { background-color: #16a34a; color: white; font-weight: bold; padding: 6px 14px; border-radius: 6px; }
        """)

    def _load_initial_data(self):
        self.patients = PatientController.list_all()
        self.exercises = list(VRExercise.objects.all())

        self.patient_combo.clear()
        for p in self.patients:
            self.patient_combo.addItem(str(p), p)

        self.ex_combo.clear()
        for ex in self.exercises:
            self.ex_combo.addItem(str(ex), ex)

        if self.patients:
            self._refresh_patient_views()

    def _active_patient(self) -> Patient | None:
        return self.patient_combo.currentData()

    def _active_exercise(self) -> VRExercise | None:
        return self.ex_combo.currentData()

    def _refresh_patient_views(self):
        p = self._active_patient()
        if not p:
            return
        p.refresh_from_db()
        self.stats_label.setText(f"Level {p.current_level} | {p.current_points} pts | {p.cp_classification} | {p.affected_limb}")
        self.plan_widget.set_active_patient(p)

        results = list(ExerciseResult.objects.filter(session__patient=p).order_by("session_id"))
        self.analytics_widget.update_results(results)

        self.badges_list.clear()
        for a in Achievement.objects.filter(patient=p).order_by("-unlocked_at"):
            self.badges_list.addItem(f"{a.badge_name} (+{a.points_bonus} pts) - {a.description}")

        self.reports_list.clear()
        for r in SessionReport.objects.filter(patient=p).order_by("-generated_at"):
            self.reports_list.addItem(f"{r.file_path} [{r.generated_at:%Y-%m-%d %H:%M}]")

    def _register_patient(self):
        if not self.p_name.text().strip() or not self.p_cp.text().strip():
            QMessageBox.warning(self, "Validation", "Please enter patient name and CP classification.")
            return
        p = PatientController.register(
            self.p_name.text(),
            self.p_age.value(),
            self.p_cp.text(),
            self.p_limb.text(),
            self.p_goal.text(),
            self.p_access.text(),
        )
        self.patients.append(p)
        self.patient_combo.addItem(str(p), p)
        self.patient_combo.setCurrentIndex(len(self.patients) - 1)
        self.p_name.clear()
        self.p_cp.clear()
        self.p_limb.clear()
        self.p_goal.clear()
        self.p_access.clear()

    def _start_vr_session(self):
        p = self._active_patient()
        ex = self._active_exercise()
        if not p or not ex:
            return
        self.session_start_ts = time.time()
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.summary_text.clear()
        self.vr_viewport.start_exercise(
            ex.category,
            self.diff_spin.value(),
            self.auto_sim_check.isChecked(),
            lambda msg: self.hud_label.setText(msg),
            self._finish_vr_session,
        )

    def _finish_vr_session(self):
        self.vr_viewport.stop_exercise()
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)

        p = self._active_patient()
        ex = self._active_exercise()
        if not p or not ex:
            return

        duration_sec = max(1, int(time.time() - self.session_start_ts))
        outcome = SessionController.complete_session(
            patient=p,
            exercise=ex,
            difficulty=self.diff_spin.value(),
            duration_sec=duration_sec,
            samples=self.vr_viewport.samples,
            targets_hit=self.vr_viewport.targets_hit,
            target_goal=self.vr_viewport.target_goal,
        )
        session = outcome["session"]
        result = outcome["result"]
        adj = outcome["adjustment"]
        unlocked = outcome["unlocked"]
        self.diff_spin.setValue(adj["new_difficulty"])

        mode_label = "ROS2_VR" if self.ros2_bridge.ros2_available else "SIMULATION"
        summary = (
            f"Session #{session.id} Saved ({mode_label}, {duration_sec}s)\n"
            f"Range: {result.movement_range_cm:.2f} cm | Accuracy: {result.accuracy_percent:.1f}% | "
            f"Speed: {result.average_speed_cm_s:.1f} cm/s\n"
            f"Smoothness: {result.smoothness_score:.1f} | Completion: {result.completion_percent:.1f}% | "
            f"Points: +{result.points_earned}\n"
            f"Adaptive Difficulty: {adj['rationale']}\n"
        )
        if unlocked:
            summary += "New Achievements: " + ", ".join(a.badge_name for a in unlocked)
        self.summary_text.setPlainText(summary)
        self._refresh_patient_views()

    def _generate_report(self):
        p = self._active_patient()
        if not p:
            return
        therapist = Therapist.objects.first()
        t_name = therapist.full_name if therapist else "Supervising Therapist"
        results = list(ExerciseResult.objects.filter(session__patient=p).order_by("session_id"))
        trend = analyze_trends(results)
        out_path = generate_patient_report(p, t_name, results, trend)
        self.report_status_label.setText(f"Saved: {out_path.name}")
        self._refresh_patient_views()

    def closeEvent(self, event):
        self.vr_viewport.stop_exercise()
        self.ros2_bridge.shutdown()
        super().closeEvent(event)
