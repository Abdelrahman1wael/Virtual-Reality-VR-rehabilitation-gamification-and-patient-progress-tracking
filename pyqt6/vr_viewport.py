import math
import random
import time
from typing import Callable, List, Optional

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor, QPainter, QPen
from PyQt6.QtWidgets import QWidget

from ros2_bridge.vr_ros2_node import VRROS2Bridge
from therapy.services.motion_analysis import MotionSample


class VR3DViewportWidget(QWidget):
    """
    Interactive 3D-projected PyQt6 VR Viewport linked to ROS 2 (VRROS2Bridge).
    Supports:
      - ARM_REACHING
      - HAND_COORDINATION
      - BALANCE_TRAINING
      - MOVEMENT_GAME
    """

    def __init__(self, ros2_bridge: VRROS2Bridge, parent=None):
        super().__init__(parent)
        self.ros2_bridge = ros2_bridge
        self.setMinimumSize(640, 420)
        self.setMouseTracking(True)

        self.running = False
        self.auto_simulate = True
        self.category = "ARM_REACHING"
        self.difficulty = 2

        self.cur_x = 0.0
        self.cur_y = 0.0
        self.cur_z = 0.0
        self.target_x = 20.0
        self.target_y = -10.0
        self.target_z = 10.0

        self.targets_hit = 0
        self.target_goal = 6
        self.start_ms = 0
        self.samples: List[MotionSample] = []

        self.hud_callback: Optional[Callable[[str], None]] = None
        self.complete_callback: Optional[Callable[[], None]] = None

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)

    def start_exercise(
        self,
        category: str,
        difficulty: int,
        auto_simulate: bool,
        hud_callback: Callable[[str], None],
        complete_callback: Callable[[], None],
    ):
        self.category = category
        self.difficulty = difficulty
        self.auto_simulate = auto_simulate
        self.hud_callback = hud_callback
        self.complete_callback = complete_callback

        self.samples.clear()
        self.cur_x = self.cur_y = self.cur_z = 0.0
        self.targets_hit = 0
        self.target_goal = 4 + difficulty
        self.start_ms = int(time.time() * 1000)
        self.running = True

        self.ros2_bridge.publish_session_command("START", category, difficulty)
        self._spawn_next_target()
        self.timer.start(75)
        self.update()

    def stop_exercise(self):
        if self.running:
            self.ros2_bridge.publish_session_command("STOP", self.category, self.difficulty)
        self.running = False
        self.timer.stop()

    def set_auto_simulate(self, enabled: bool):
        self.auto_simulate = enabled

    def _spawn_next_target(self):
        spread = 18.0 + self.difficulty * 6.0
        if self.category == "ARM_REACHING":
            self.target_x = random.uniform(-spread, spread)
            self.target_y = -random.uniform(2.0, spread * 0.75)
            self.target_z = random.uniform(-16.0, 16.0)
        elif self.category == "HAND_COORDINATION":
            self.target_x = random.uniform(8.0, spread)
            self.target_y = -random.uniform(4.0, 20.0)
            self.target_z = random.uniform(-10.0, 10.0)
        elif self.category == "BALANCE_TRAINING":
            self.target_x = random.choice([-1, 1]) * random.uniform(12.0, spread * 0.8)
            self.target_y = 10.0
            self.target_z = 0.0
        else:
            self.target_x = random.uniform(-spread, spread)
            self.target_y = random.uniform(-spread * 0.6, spread * 0.6)
            self.target_z = random.uniform(-18.0, 18.0)

        self.ros2_bridge.publish_target_pose_cm(self.target_x, self.target_y, self.target_z)

    def _tick(self):
        if not self.running:
            return

        pose, ros_grip, ros_balance = self.ros2_bridge.get_latest_telemetry()
        if self.ros2_bridge.ros2_available and pose is not None:
            self.cur_x, self.cur_y, self.cur_z = pose
            self._record_and_evaluate(grip_override=ros_grip, balance_override=ros_balance)
        elif self.auto_simulate:
            step_rate = 0.14 + (self.difficulty * 0.025)
            tremor = max(0.2, 1.3 - self.difficulty * 0.15)
            self.cur_x += (self.target_x - self.cur_x) * step_rate + random.gauss(0, tremor)
            self.cur_y += (self.target_y - self.cur_y) * step_rate + random.gauss(0, tremor)
            self.cur_z += (self.target_z - self.cur_z) * step_rate + random.gauss(0, tremor)
            self._record_and_evaluate()

    def mouseMoveEvent(self, event):
        if not self.running or self.auto_simulate:
            return
        pos = event.position()
        self.cur_x = (pos.x() - self.width() / 2.0) / 6.0
        self.cur_y = (pos.y() - self.height() / 2.0) / 6.0
        self.cur_z = self.target_z
        self._record_and_evaluate()

    def _record_and_evaluate(self, grip_override: Optional[float] = None, balance_override: Optional[float] = None):
        now_ms = int(time.time() * 1000) - self.start_ms
        dist = math.sqrt(
            (self.cur_x - self.target_x) ** 2
            + (self.cur_y - self.target_y) ** 2
            + (self.cur_z - self.target_z) ** 2
        )
        grip = grip_override if grip_override is not None else ((0.9 if dist < 9.0 else 0.2) if self.category == "HAND_COORDINATION" else 0.0)
        balance = balance_override if balance_override is not None else ((self.cur_x * 0.6) if self.category == "BALANCE_TRAINING" else 0.0)

        self.samples.append(
            MotionSample(
                timestamp_ms=now_ms,
                pos_x=self.cur_x,
                pos_y=self.cur_y,
                pos_z=self.cur_z,
                target_x=self.target_x,
                target_y=self.target_y,
                target_z=self.target_z,
                grip_strength=grip,
                balance_shift_x=balance,
            )
        )
        self.update()

        hit_threshold = max(4.5, 9.5 - self.difficulty * 0.9)
        if dist <= hit_threshold:
            self.targets_hit += 1
            if self.targets_hit >= self.target_goal:
                self.stop_exercise()
                if self.hud_callback:
                    self.hud_callback(f"Completed {self.targets_hit}/{self.target_goal} targets!")
                if self.complete_callback:
                    self.complete_callback()
                return
            self._spawn_next_target()

        if self.hud_callback:
            self.hud_callback(
                f"{self.category} | Targets: {self.targets_hit}/{self.target_goal} | "
                f"Dist: {dist:.1f} cm | Grip: {grip * 100:.0f}%"
            )

    def _project(self, x_cm: float, y_cm: float, z_cm: float) -> tuple[float, float, float]:
        fov = 280.0
        depth = max(40.0, 140.0 + z_cm)
        scale = fov / depth
        sx = self.width() / 2.0 + (x_cm * 3.2) * scale
        sy = self.height() / 2.0 + (y_cm * 3.2) * scale
        return sx, sy, scale

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor("#0f172a"))

        # Perspective floor grid
        painter.setPen(QPen(QColor("#1e293b"), 1))
        for gx in range(-60, 61, 20):
            x1, y1, _ = self._project(gx, 32, -40)
            x2, y2, _ = self._project(gx, 32, 60)
            painter.drawLine(int(x1), int(y1), int(x2), int(y2))
        for gz in range(-40, 61, 20):
            x1, y1, _ = self._project(-60, 32, gz)
            x2, y2, _ = self._project(60, 32, gz)
            painter.drawLine(int(x1), int(y1), int(x2), int(y2))

        if self.category == "HAND_COORDINATION":
            rx, ry, rs = self._project(-28, 22, 0)
            painter.setPen(QPen(QColor("#0ea5e9"), 2))
            painter.setBrush(QColor("#0369a1"))
            painter.drawRect(int(rx - 18 * rs), int(ry - 10 * rs), int(36 * rs), int(20 * rs))

        # 3D trajectory breadcrumbs
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#f59e0b"))
        for s in self.samples[-100::2]:
            bx, by, bs = self._project(s.pos_x, s.pos_y, s.pos_z)
            r = max(2, int(3 * bs))
            painter.drawEllipse(int(bx - r), int(by - r), r * 2, r * 2)

        # Target sphere
        tx, ty, ts = self._project(self.target_x, self.target_y, self.target_z)
        tr = max(8, int(14 * ts))
        painter.setPen(QPen(QColor("#bbf7d0"), 2))
        painter.setBrush(QColor("#22c55e"))
        painter.drawEllipse(int(tx - tr), int(ty - tr), tr * 2, tr * 2)

        # Patient hand / balance cursor
        hx, hy, hs = self._project(self.cur_x, self.cur_y, self.cur_z)
        hr = max(6, int(11 * hs))
        painter.setPen(QPen(QColor("#e0f2fe"), 2))
        painter.setBrush(QColor("#38bdf8"))
        painter.drawEllipse(int(hx - hr), int(hy - hr), hr * 2, hr * 2)
