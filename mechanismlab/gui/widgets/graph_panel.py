"""Matplotlib graphs of a precomputed series. Drawing is separate from the solver."""

from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from mechanismlab.gui.theme import colors_for

import matplotlib

matplotlib.use("QtAgg")
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure


PLOTS = [
    ("position_time", "Position versus time"),
    ("velocity_time", "Velocity versus time"),
    ("acceleration_time", "Acceleration versus time"),
    ("angle_crank", "Angular displacement versus crank angle"),
    ("omega_crank", "Angular velocity versus crank angle"),
    ("alpha_crank", "Angular acceleration versus crank angle"),
]


class GraphPanel(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.figure = Figure(figsize=(7.2, 3.4), layout="constrained")
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.canvas.setMinimumHeight(220)
        self.ax = self.figure.add_subplot(111)
        self.cursor = None
        self.kind = "position_time"
        self.columns: dict | None = None
        self.theme = "light"
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 4)
        layout.setSpacing(4)
        row = QHBoxLayout()
        self.selector = QComboBox()
        self.selector.setMinimumWidth(220)
        for key, label in PLOTS:
            self.selector.addItem(label, key)
        self.selector.currentIndexChanged.connect(self._kind_changed)
        row.addWidget(self.selector, 1)
        self.export_png = QPushButton("Export PNG")
        self.export_csv = QPushButton("Export CSV")
        row.addWidget(self.export_png)
        row.addWidget(self.export_csv)
        layout.addLayout(row)
        self.note = QLabel(
            "The graph is computed over one input revolution. Animation speed does not change it."
        )
        self.note.setWordWrap(False)
        layout.addWidget(self.note)
        layout.addWidget(self.canvas, 1)
        self._style()

    def set_theme(self, name: str) -> None:
        self.theme = name
        self.draw()

    def set_series(self, columns: dict | None) -> None:
        self.columns = columns
        self.draw()

    def set_cursor(self, x_value: float) -> None:
        if self.cursor is not None:
            self.cursor.set_xdata([x_value, x_value])
            self.canvas.draw_idle()

    def _kind_changed(self) -> None:
        self.kind = str(self.selector.currentData())
        self.draw()

    def draw(self) -> None:
        self.ax.clear()
        self.cursor = None
        self._style()
        if not self.columns:
            self.ax.set_title("No series yet")
            self.canvas.draw_idle()
            return
        kind = self.kind
        time = self.columns["time_s"]
        crank = self.columns["theta_wrapped_deg"]
        has_point = "x_mm" in self.columns
        if kind == "position_time":
            if has_point:
                self.ax.plot(time, self.columns["x_mm"], label="x")
                self.ax.plot(time, self.columns["y_mm"], label="y")
                self.ax.set_ylabel("Position (mm)")
                self.ax.set_title("Position of the traced point")
            else:
                self.ax.plot(time, self.columns["theta_unwrapped_deg"], label="input angle", color="#0F4C81")
                self.ax.set_ylabel("Input angle (deg)")
                self.ax.set_title("Input angular position — output position is not computed")
            self.ax.set_xlabel("Time (s)")
        elif kind == "velocity_time":
            if has_point:
                self.ax.plot(time, self.columns["speed_mm_s"], label="speed", color="#1D4ED8")
                self.ax.set_ylabel("Speed (mm/s)")
                self.ax.set_title("Speed of the traced point")
            else:
                self.ax.plot(time, self.columns["omega_rad_s"], label="input Ω", color="#1D4ED8")
                self.ax.set_ylabel("Angular velocity (rad/s)")
                self.ax.set_title("Input angular velocity — output velocity is not computed")
            self.ax.set_xlabel("Time (s)")
        elif kind == "acceleration_time":
            if has_point:
                self.ax.plot(time, self.columns["accel_mm_s2"], label="acceleration", color="#B45309")
                self.ax.set_ylabel("Acceleration (mm/s²)")
                self.ax.set_title("Acceleration magnitude of the traced point")
            else:
                self.ax.plot(time, self.columns["alpha_rad_s2"], label="input α", color="#B45309")
                self.ax.set_ylabel("Angular acceleration (rad/s²)")
                self.ax.set_title("Input angular acceleration — output acceleration is not computed")
            self.ax.set_xlabel("Time (s)")
        elif kind == "angle_crank":
            self.ax.plot(crank, self.columns["theta_unwrapped_deg"], color="#0F4C81")
            self.ax.set_xlabel("Crank angle (deg, wrapped)")
            self.ax.set_ylabel("Angular displacement (deg)")
            self.ax.set_title("Input angular displacement against crank angle")
        elif kind == "omega_crank":
            self.ax.plot(crank, self.columns["omega_rad_s"], color="#1D4ED8")
            self.ax.set_xlabel("Crank angle (deg, wrapped)")
            self.ax.set_ylabel("Angular velocity (rad/s)")
            self.ax.set_title("Input angular velocity against crank angle")
        else:
            self.ax.plot(crank, self.columns["alpha_rad_s2"], color="#B45309")
            self.ax.set_xlabel("Crank angle (deg, wrapped)")
            self.ax.set_ylabel("Angular acceleration (rad/s²)")
            self.ax.set_title("Input angular acceleration against crank angle")
        self.ax.legend(loc="best", fontsize=8)
        self.ax.grid(True, color="#D0D7DE" if self.theme == "light" else "#334155")
        x0 = time[0] if kind.endswith("time") else crank[0]
        self.cursor = self.ax.axvline(x0, color="#C2410C", linewidth=1)
        self.canvas.draw_idle()

    def _style(self) -> None:
        palette = colors_for(self.theme)
        face = palette.scene
        ink = palette.ink
        self.figure.set_facecolor(face)
        self.ax.set_facecolor(face)
        self.ax.tick_params(colors=ink)
        self.ax.xaxis.label.set_color(ink)
        self.ax.yaxis.label.set_color(ink)
        self.ax.title.set_color(ink)
        for spine in self.ax.spines.values():
            spine.set_color(palette.axis)
        if self.ax.get_legend():
            for text in self.ax.get_legend().get_texts():
                text.set_color(ink)
