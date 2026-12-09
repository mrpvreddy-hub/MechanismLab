"""Course home page."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from mechanismlab.core.constants import (
    AUTHOR,
    COLLEGE,
    COURSE_CODE,
    COURSE_TITLE,
    PREREQUISITE,
    PROGRAMME,
    REGULATION,
    SCHEME,
    SEMESTER,
)
from mechanismlab.data.repository import Repository

QUICK = [
    ("beam-engine", "Beam engine"),
    ("crank-slotted-lever", "Quick return"),
    ("peaucellier", "Peaucellier"),
    ("slider-crank-analysis", "Slider-crank"),
    ("ackermann-steering", "Ackermann"),
    ("hooke-double", "Double Hooke's joint"),
    ("cam-roller", "Roller cam"),
    ("epicyclic-train", "Epicyclic train"),
]


class DashboardPage(QWidget):
    def __init__(self, repo: Repository, host) -> None:
        super().__init__()
        self.repo = repo
        self.host = host
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        body = QWidget()
        self.layout = QVBoxLayout(body)
        self.layout.setContentsMargins(8, 8, 8, 8)
        self.layout.setSpacing(12)
        scroll.setWidget(body)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)
        self.refresh()

    def refresh(self) -> None:
        while self.layout.count():
            item = self.layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        counts = self.repo.counts()
        title = QLabel(f"{COURSE_CODE}  {COURSE_TITLE}")
        title.setObjectName("pageTitle")
        self.layout.addWidget(title)
        subtitle = QLabel(
            f"Developed by {AUTHOR}, {COLLEGE}\n"
            f"{PROGRAMME}  ·  {SEMESTER}  ·  Regulation {REGULATION}\n"
            f"Prerequisite {PREREQUISITE}. Credits {SCHEME['credits']}. "
            f"CIE {SCHEME['cie']} + SEE {SCHEME['see']} = {SCHEME['total_marks']}. "
            f"Hours: L {SCHEME['lecture_hours']}, T {SCHEME['tutorial_hours']}, "
            f"P {SCHEME['practical_hours']}, SL {SCHEME['self_learning_hours']}, "
            f"total {SCHEME['total_hours']}."
        )
        subtitle.setWordWrap(True)
        self.layout.addWidget(subtitle)

        stats = QHBoxLayout()
        for label, value in (
            ("Syllabus topics", counts["topics"]),
            ("Models validated", counts["ready"]),
            ("Topics you have opened", counts["explored"]),
        ):
            stats.addWidget(self._stat(label, str(value)))
        self.layout.addLayout(stats)

        note = QLabel(
            "Units I to V are drawn from tested kinematic models. "
            "A topic is marked validated only when an automated test checks its equations."
        )
        note.setWordWrap(True)
        note.setObjectName("banner")
        self.layout.addWidget(note)

        pipeline = QPushButton("Open the animation pipeline check")
        pipeline.clicked.connect(self.host.open_pipeline)
        self.layout.addWidget(pipeline, alignment=Qt.AlignmentFlag.AlignLeft)

        self.layout.addWidget(self._heading("Syllabus units"))
        grid = QGridLayout()
        explored = self.repo.explored_codes()
        for index, unit in enumerate(self.repo.units()):
            topics = self.repo.mechanisms(unit.code)
            seen = sum(1 for topic in topics if topic.code in explored)
            button = QPushButton(
                f"Unit {unit.number}\n{unit.title}\n{len(topics)} topics  ·  {seen} opened\n{unit.outcomes}"
            )
            button.setObjectName("cardButton")
            button.setMinimumHeight(110)
            button.clicked.connect(lambda _checked=False, code=unit.code: self.host.show_unit(code))
            grid.addWidget(button, index // 2, index % 2)
        self.layout.addLayout(grid)

        self.layout.addWidget(self._heading("Quick access"))
        quick = QGridLayout()
        quick.setHorizontalSpacing(8)
        quick.setVerticalSpacing(8)
        for index, (code, label) in enumerate(QUICK):
            button = QPushButton(label)
            button.setMinimumHeight(36)
            button.clicked.connect(lambda _checked=False, mechanism=code: self.host.open_mechanism(mechanism))
            quick.addWidget(button, index // 4, index % 4)
        self.layout.addLayout(quick)

        self.layout.addWidget(self._heading("Recently opened"))
        recent = self.repo.recent()
        if not recent:
            self.layout.addWidget(QLabel("Nothing has been opened yet."))
        for item in recent:
            button = QPushButton(f"{item.title}    {item.accessed_at}")
            button.clicked.connect(lambda _checked=False, code=item.mechanism_code: self._open_recent(code))
            self.layout.addWidget(button)

        self.layout.addWidget(self._heading("Recommended experiments"))
        seen_units = set()
        for experiment in self.repo.experiments():
            if experiment.unit_code in seen_units:
                continue
            seen_units.add(experiment.unit_code)
            button = QPushButton(f"{experiment.unit_code}  ·  {experiment.title}")
            button.clicked.connect(
                lambda _checked=False, code=experiment.mechanism_code: self.host.open_mechanism(code)
            )
            self.layout.addWidget(button)
        self.layout.addStretch(1)

    def _open_recent(self, code: str) -> None:
        if code == "pipeline-check":
            self.host.open_pipeline()
        else:
            self.host.open_mechanism(code)

    def _heading(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setObjectName("sectionTitle")
        return label

    def _stat(self, caption: str, value: str) -> QFrame:
        frame = QFrame()
        frame.setObjectName("card")
        layout = QVBoxLayout(frame)
        number = QLabel(value)
        number.setObjectName("statValue")
        layout.addWidget(number)
        layout.addWidget(QLabel(caption))
        return frame
