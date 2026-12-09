"""Transport controls for the simulation clock."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QSlider,
    QVBoxLayout,
    QWidget,
)


class PlaybackBar(QWidget):
    play_clicked = Signal()
    pause_clicked = Signal()
    stop_clicked = Signal()
    reset_clicked = Signal()
    step_forward_clicked = Signal()
    step_back_clicked = Signal()
    speed_changed = Signal(float)
    timestep_changed = Signal(float)
    mode_changed = Signal(str)
    rotation_changed = Signal(int)
    play_direction_changed = Signal(int)
    scrubbed = Signal(float)

    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 0)
        layout.setSpacing(6)
        transport = QHBoxLayout()
        transport.setSpacing(6)
        self.play = self._button("Play", self.play_clicked)
        self.pause = self._button("Pause", self.pause_clicked)
        self.stop = self._button("Stop", self.stop_clicked)
        self.reset = self._button("Reset", self.reset_clicked)
        self.back = self._button("Step back", self.step_back_clicked)
        self.forward = self._button("Step forward", self.step_forward_clicked)
        for button in (self.play, self.pause, self.stop, self.reset, self.back, self.forward):
            transport.addWidget(button)
        transport.addStretch(1)
        self.clock = QLabel("t = 0.000 s")
        self.clock.setMinimumWidth(96)
        transport.addWidget(self.clock)
        layout.addLayout(transport)

        controls = QHBoxLayout()
        controls.setSpacing(8)
        self.speed = QSlider(Qt.Orientation.Horizontal)
        self.speed.setRange(25, 300)
        self.speed.setValue(100)
        self.speed.setMinimumWidth(90)
        self.speed.setMaximumWidth(140)
        self.speed.valueChanged.connect(lambda value: self.speed_changed.emit(value / 100))
        controls.addWidget(QLabel("Speed"))
        controls.addWidget(self.speed)

        self.step = QDoubleSpinBox()
        self.step.setRange(0.005, 0.2)
        self.step.setSingleStep(0.005)
        self.step.setDecimals(3)
        self.step.setValue(0.02)
        self.step.setSuffix(" s")
        self.step.setMinimumWidth(88)
        self.step.valueChanged.connect(self.timestep_changed.emit)
        controls.addWidget(QLabel("Step"))
        controls.addWidget(self.step)

        self.rotation = QComboBox()
        self.rotation.addItem("CCW", 1)
        self.rotation.addItem("CW", -1)
        self.rotation.setMinimumWidth(72)
        self.rotation.currentIndexChanged.connect(
            lambda: self.rotation_changed.emit(int(self.rotation.currentData()))
        )
        controls.addWidget(QLabel("Rotation"))
        controls.addWidget(self.rotation)

        self.direction = QComboBox()
        self.direction.addItem("Time forward", 1)
        self.direction.addItem("Time reverse", -1)
        self.direction.setMinimumWidth(120)
        self.direction.currentIndexChanged.connect(
            lambda: self.play_direction_changed.emit(int(self.direction.currentData()))
        )
        controls.addWidget(self.direction)

        self.mode = QComboBox()
        self.mode.addItem("Loop", "loop")
        self.mode.addItem("Single cycle", "single")
        self.mode.addItem("Continuous", "continuous")
        self.mode.setMinimumWidth(120)
        self.mode.currentIndexChanged.connect(lambda: self.mode_changed.emit(str(self.mode.currentData())))
        controls.addWidget(self.mode)

        self.scrub = QSlider(Qt.Orientation.Horizontal)
        self.scrub.setRange(0, 1000)
        self.scrub.setMinimumWidth(80)
        self.scrub.sliderMoved.connect(lambda value: self.scrubbed.emit(value / 1000))
        controls.addWidget(self.scrub, 1)
        layout.addLayout(controls)

    def set_fraction(self, fraction: float, time_s: float) -> None:
        self.scrub.blockSignals(True)
        self.scrub.setValue(int(max(0.0, min(1.0, fraction)) * 1000))
        self.scrub.blockSignals(False)
        self.clock.setText(f"t = {time_s:.3f} s")

    def _button(self, text: str, signal: Signal) -> QPushButton:
        button = QPushButton(text)
        button.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        button.clicked.connect(signal.emit)
        return button
