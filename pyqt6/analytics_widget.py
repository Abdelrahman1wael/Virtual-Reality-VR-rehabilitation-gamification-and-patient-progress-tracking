from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from therapy.services.progress_prediction import analyze_trends


class _LineChartCanvas(QWidget):
    def __init__(self, title: str, color_hex: str, y_max: float, parent=None):
        super().__init__(parent)
        self.title = title
        self.color = QColor(color_hex)
        self.y_max = y_max
        self.values: list[float] = []
        self.setMinimumSize(440, 280)

    def set_data(self, values: list[float], y_max: float):
        self.values = values
        self.y_max = y_max
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor("#ffffff"))
        painter.setPen(QPen(QColor("#cbd5e1"), 1))
        painter.drawRect(0, 0, self.width() - 1, self.height() - 1)

        pad_l, pad_r, pad_t, pad_b = 46, 20, 36, 36
        painter.setPen(QColor("#0f172a"))
        painter.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        painter.drawText(0, 8, self.width(), 24, Qt.AlignmentFlag.AlignCenter, self.title)

        painter.setPen(QPen(QColor("#64748b"), 1))
        painter.drawLine(pad_l, pad_t, pad_l, self.height() - pad_b)
        painter.drawLine(pad_l, self.height() - pad_b, self.width() - pad_r, self.height() - pad_b)

        if not self.values:
            painter.setPen(QColor("#94a3b8"))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "No sessions recorded yet")
            return

        plot_w = self.width() - pad_l - pad_r
        plot_h = self.height() - pad_t - pad_b
        n = len(self.values)
        pts = []
        for i, val in enumerate(self.values):
            x = pad_l + (plot_w / 2 if n == 1 else (i / (n - 1)) * plot_w)
            y = (self.height() - pad_b) - (min(val, self.y_max) / self.y_max) * plot_h
            pts.append((x, y, val, f"S{i + 1}"))

        painter.setPen(QPen(self.color, 2.5))
        for i in range(len(pts) - 1):
            painter.drawLine(int(pts[i][0]), int(pts[i][1]), int(pts[i + 1][0]), int(pts[i + 1][1]))

        painter.setFont(QFont("Segoe UI", 8))
        for x, y, val, label in pts:
            painter.setPen(QPen(QColor("#ffffff"), 1))
            painter.setBrush(self.color)
            painter.drawEllipse(int(x - 4), int(y - 4), 8, 8)
            painter.setPen(QColor("#334155"))
            painter.drawText(int(x - 14), int(y - 10), f"{val:.1f}")
            painter.drawText(int(x - 8), self.height() - pad_b + 16, label)


class AnalyticsWidget(QWidget):
    """PyQt6 dual-chart view for Accuracy (%) and Movement Range (cm) across sessions."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)

        charts_row = QHBoxLayout()
        self.acc_chart = _LineChartCanvas("Movement Accuracy Across Sessions (%)", "#0284c7", 100.0)
        self.rng_chart = _LineChartCanvas("Movement Range (ROM) Across Sessions (cm)", "#16a34a", 60.0)
        charts_row.addWidget(self.acc_chart)
        charts_row.addWidget(self.rng_chart)
        layout.addLayout(charts_row, 1)

        self.trend_label = QLabel("Select a patient to view progress trends.")
        self.trend_label.setWordWrap(True)
        self.trend_label.setStyleSheet(
            "background-color: #ecfeff; color: #0e7490; border: 1px solid #06b6d4; "
            "border-radius: 6px; padding: 10px; font-weight: bold;"
        )
        layout.addWidget(self.trend_label)

    def update_results(self, results):
        accs = [r.accuracy_percent for r in results]
        rngs = [r.movement_range_cm for r in results]
        self.acc_chart.set_data(accs, 100.0)
        self.rng_chart.set_data(rngs, max(60.0, max(rngs, default=60.0) + 10.0))

        trend = analyze_trends(results)
        self.trend_label.setText("Progress Prediction & Trend Analysis: " + trend["summary_text"])
