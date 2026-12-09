"""Closed-form calculators that already have tests."""

from PySide6.QtWidgets import (
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QLabel,
    QPushButton,
    QScrollArea,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from mechanismlab.core.exceptions import MechanismLabError
from mechanismlab.education.lecture_examples import DOF_EXAMPLES
from mechanismlab.kinematics.dof import planar_mobility, spatial_mobility
from mechanismlab.kinematics.gears import spur_centre_distance
from mechanismlab.kinematics.grashof import classify_four_bar
from mechanismlab.kinematics.quick_return import slotted_lever_timing


class CalculationsPage(QWidget):
    def __init__(self, repo, host) -> None:
        super().__init__()
        self.host = host
        layout = QVBoxLayout(self)
        title = QLabel("Engineering calculations")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        note = QLabel(
            "Each result below is the same function the automated tests call. "
            "Position, velocity and acceleration of a mechanism appear in its workspace once that model is tested."
        )
        note.setWordWrap(True)
        layout.addWidget(note)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(14)
        for block in (
            self._lecture(),
            self._planar(),
            self._spatial(),
            self._grashof(),
            self._quick(),
            self._centre(),
        ):
            body_layout.addWidget(block)
        body_layout.addStretch(1)
        scroll.setWidget(body)
        layout.addWidget(scroll, 1)
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setFontFamily("Consolas")
        self.output.setMinimumHeight(140)
        self.output.setMaximumHeight(220)
        layout.addWidget(self.output)

    def _show(self, builder) -> None:
        try:
            self.output.setPlainText(builder().as_text())
        except MechanismLabError as exc:
            self.output.setPlainText(str(exc))

    def _box(self, low, high, value, step=1, decimals=0) -> QDoubleSpinBox:
        box = QDoubleSpinBox()
        box.setRange(low, high)
        box.setValue(value)
        box.setDecimals(decimals)
        box.setSingleStep(step)
        return box

    def _block(self, title: str, form: QFormLayout, button: QPushButton) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        heading = QLabel(title)
        heading.setObjectName("sectionTitle")
        layout.addWidget(heading)
        layout.addLayout(form)
        layout.addWidget(button)
        return widget

    def _lecture(self) -> QWidget:
        form = QFormLayout()
        self._examples = DOF_EXAMPLES
        choice = QComboBox()
        for example in DOF_EXAMPLES:
            choice.addItem(example.title)
        form.addRow("Figure", choice)
        button = QPushButton("Work this lecture example")
        button.clicked.connect(lambda: self._show_lecture(choice.currentIndex()))
        return self._block("Lecture examples — how many degrees of freedom?", form, button)

    def _show_lecture(self, index: int) -> None:
        example = self._examples[index]
        solved = planar_mobility(example.n, example.j1, example.j2)
        note = (
            "Each 1-DOF joint removes two planar freedoms, so j1 is multiplied by 2. "
            "A slide that writes M = 3(n − 1) − j1 − j2 has left that factor out."
        )
        self.output.setPlainText(example.picture + "\n\n" + note + "\n\n" + solved.as_text())

    def _planar(self) -> QWidget:
        form = QFormLayout()
        n, j1, j2 = self._box(1, 20, 4), self._box(0, 30, 4), self._box(0, 10, 0)
        form.addRow("Links n", n)
        form.addRow("Lower pairs j1", j1)
        form.addRow("Higher pairs j2", j2)
        button = QPushButton("Calculate planar mobility")
        button.clicked.connect(lambda: self._show(lambda: planar_mobility(n.value(), j1.value(), j2.value())))
        return self._block("Planar Gruebler / Kutzbach mobility", form, button)

    def _spatial(self) -> QWidget:
        form = QFormLayout()
        boxes = [self._box(1, 20, 2)] + [self._box(0, 20, 1 if index == 0 else 0) for index in range(5)]
        form.addRow("Links n", boxes[0])
        for index, box in enumerate(boxes[1:], start=1):
            form.addRow(f"j{index}", box)
        button = QPushButton("Calculate spatial mobility")
        button.clicked.connect(lambda: self._show(lambda: spatial_mobility(*(box.value() for box in boxes))))
        return self._block("Spatial Kutzbach mobility", form, button)

    def _grashof(self) -> QWidget:
        form = QFormLayout()
        crank, coupler, output, fixed = (self._box(10, 2000, value, decimals=1) for value in (60, 250, 280, 200))
        form.addRow("Crank (mm)", crank)
        form.addRow("Coupler (mm)", coupler)
        form.addRow("Output (mm)", output)
        form.addRow("Fixed (mm)", fixed)
        button = QPushButton("Classify the four-bar")
        button.clicked.connect(
            lambda: self._show(lambda: classify_four_bar(crank.value(), coupler.value(), output.value(), fixed.value()))
        )
        return self._block("Four-bar assembly and Grashof class", form, button)

    def _quick(self) -> QWidget:
        form = QFormLayout()
        crank, centre = self._box(5, 400, 50, decimals=1), self._box(5, 400, 100, decimals=1)
        form.addRow("Crank r (mm)", crank)
        form.addRow("Centre distance d (mm)", centre)
        button = QPushButton("Calculate the time ratio")
        button.clicked.connect(lambda: self._show(lambda: slotted_lever_timing(crank.value(), centre.value())))
        return self._block("Crank and slotted-lever time ratio", form, button)

    def _centre(self) -> QWidget:
        form = QFormLayout()
        module = self._box(0.5, 20, 4, 0.5, 2)
        z1, z2 = self._box(8, 200, 20), self._box(8, 200, 40)
        form.addRow("Module (mm)", module)
        form.addRow("Teeth z1", z1)
        form.addRow("Teeth z2", z2)
        button = QPushButton("Calculate centre distance")
        button.clicked.connect(lambda: self._show(lambda: spur_centre_distance(module.value(), z1.value(), z2.value())))
        return self._block("External spur centre distance", form, button)
