from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QTextEdit,
    QVBoxLayout,
)

from therapy.models import Patient, RehabilitationPlan, VRExercise


class TherapistPlanWidget(QGroupBox):
    """PyQt6 panel to configure therapist-approved difficulty bounds and clinical notes."""

    def __init__(self, parent=None):
        super().__init__("Therapist-Supervised Rehabilitation Plan", parent)
        self.active_patient: Patient | None = None
        self.exercises = list(VRExercise.objects.all())

        layout = QVBoxLayout(self)
        grid = QGridLayout()

        self.ex_combo = QComboBox()
        for ex in self.exercises:
            self.ex_combo.addItem(ex.name, ex)
        self.ex_combo.currentIndexChanged.connect(self.load_plan)

        self.min_diff = QSpinBox()
        self.min_diff.setRange(1, 5)
        self.min_diff.setValue(1)

        self.max_diff = QSpinBox()
        self.max_diff.setRange(1, 5)
        self.max_diff.setValue(4)

        self.cur_diff = QSpinBox()
        self.cur_diff.setRange(1, 5)
        self.cur_diff.setValue(2)

        self.weekly_spin = QSpinBox()
        self.weekly_spin.setRange(1, 14)
        self.weekly_spin.setValue(3)

        grid.addWidget(QLabel("VR Exercise:"), 0, 0)
        grid.addWidget(self.ex_combo, 0, 1, 1, 3)
        grid.addWidget(QLabel("Min Approved Diff:"), 1, 0)
        grid.addWidget(self.min_diff, 1, 1)
        grid.addWidget(QLabel("Max Approved Diff:"), 1, 2)
        grid.addWidget(self.max_diff, 1, 3)
        grid.addWidget(QLabel("Current Difficulty:"), 2, 0)
        grid.addWidget(self.cur_diff, 2, 1)
        grid.addWidget(QLabel("Weekly Sessions:"), 2, 2)
        grid.addWidget(self.weekly_spin, 2, 3)
        layout.addLayout(grid)

        self.adaptive_check = QCheckBox("Enable Adaptive Difficulty (within therapist-approved bounds)")
        self.adaptive_check.setChecked(True)
        layout.addWidget(self.adaptive_check)

        layout.addWidget(QLabel("Clinical Notes & Accessibility Guardrails:"))
        self.notes_edit = QTextEdit()
        self.notes_edit.setMaximumHeight(75)
        layout.addWidget(self.notes_edit)

        btn_row = QHBoxLayout()
        save_btn = QPushButton("Save Therapist Plan")
        save_btn.clicked.connect(self.save_plan)
        self.status_label = QLabel()
        btn_row.addWidget(save_btn)
        btn_row.addWidget(self.status_label, 1)
        layout.addLayout(btn_row)

    def set_active_patient(self, patient: Patient):
        self.active_patient = patient
        self.load_plan()

    def load_plan(self):
        ex: VRExercise | None = self.ex_combo.currentData()
        if not self.active_patient or not ex:
            return
        plan = RehabilitationPlan.objects.filter(patient=self.active_patient, exercise=ex).first()
        if plan:
            self.min_diff.setValue(plan.approved_min_difficulty)
            self.max_diff.setValue(plan.approved_max_difficulty)
            self.cur_diff.setValue(plan.current_difficulty)
            self.weekly_spin.setValue(plan.weekly_target_sessions)
            self.adaptive_check.setChecked(plan.adaptive_enabled)
            self.notes_edit.setPlainText(plan.clinical_notes)
            self.status_label.setText("Loaded saved plan.")
        else:
            self.min_diff.setValue(1)
            self.max_diff.setValue(4)
            self.cur_diff.setValue(ex.default_difficulty)
            self.weekly_spin.setValue(3)
            self.adaptive_check.setChecked(True)
            self.notes_edit.clear()
            self.status_label.setText("No custom plan yet; using defaults.")

    def save_plan(self):
        ex: VRExercise | None = self.ex_combo.currentData()
        if not self.active_patient or not ex:
            return
        min_d = self.min_diff.value()
        max_d = max(min_d, self.max_diff.value())
        cur_d = max(min_d, min(max_d, self.cur_diff.value()))
        RehabilitationPlan.objects.update_or_create(
            patient=self.active_patient,
            exercise=ex,
            defaults={
                "therapist_id": self.active_patient.therapist_id or 1,
                "approved_min_difficulty": min_d,
                "approved_max_difficulty": max_d,
                "current_difficulty": cur_d,
                "weekly_target_sessions": self.weekly_spin.value(),
                "adaptive_enabled": self.adaptive_check.isChecked(),
                "clinical_notes": self.notes_edit.toPlainText().strip(),
            },
        )
        self.status_label.setText(f"Saved plan for {self.active_patient.full_name} ({ex.name}).")
