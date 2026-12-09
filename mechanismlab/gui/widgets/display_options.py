"""Switches for what the schematic draws."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QCheckBox, QFormLayout, QPushButton, QSizePolicy, QSlider, QVBoxLayout, QWidget


class DisplayOptions(QWidget):
    changed = Signal()

    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
        self.solid = self._check("Solid 3D view", True)
        self.dimensions = self._check("Lengths", True)
        self.labels = self._check("Labels", True)
        self.velocity = self._check("Velocity vectors", True)
        self.acceleration = self._check("Acceleration vectors", True)
        self.trajectory = self._check("Trajectory", True)
        self.axes = self._check("Coordinate axes", True)
        for box in (self.solid, self.dimensions, self.labels, self.velocity, self.acceleration, self.trajectory, self.axes):
            form.addRow(box)
        self.scale = QSlider(Qt.Orientation.Horizontal)
        self.scale.setRange(8, 60)
        self.scale.setValue(22)
        self.scale.valueChanged.connect(lambda: self.changed.emit())
        form.addRow("Scale", self.scale)
        layout.addLayout(form)
        self.fit = QPushButton("Fit view")
        self.shot = QPushButton("Save screenshot")
        self.fullscreen = QPushButton("Full screen")
        self.highlight = QPushButton("Highlight next link")
        self.equations = QCheckBox("Hide governing equations")
        self.equations.toggled.connect(lambda: self.changed.emit())
        for widget in (self.fit, self.shot, self.fullscreen, self.highlight, self.equations):
            layout.addWidget(widget)
        layout.addStretch(1)

    def pixels_per_mm(self) -> float:
        return self.scale.value() / 10

    def _check(self, text: str, checked: bool) -> QCheckBox:
        box = QCheckBox(text)
        box.setMinimumHeight(24)
        box.setChecked(checked)
        box.toggled.connect(lambda: self.changed.emit())
        return box
