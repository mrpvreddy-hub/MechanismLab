"""Course-outcome quiz. The questions are the seeded bank, scored locally."""

import json

from PySide6.QtWidgets import (
    QButtonGroup,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from mechanismlab.assessment import grade
from mechanismlab.data.repository import Repository

_QUIZ_TITLES = {
    "A9313.1": "Links, pairs and inversions",
    "A9313.2": "Position, velocity and acceleration",
    "A9313.3": "Selecting a mechanism",
    "A9313.4": "Gears",
    "A9313.5": "Cams",
}


def _quiz_title(code: str) -> str:
    return _QUIZ_TITLES.get(code, "Quiz")


class AssessmentPage(QWidget):
    def __init__(self, repo: Repository, host) -> None:
        super().__init__()
        self.repo = repo
        self.host = host
        self.rows = []
        self.groups: list[tuple] = []
        layout = QVBoxLayout(self)
        title = QLabel("Assessment and quiz")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        note = QLabel(
            "Choose one answer for every question, then submit. The score is stored on this computer."
        )
        note.setWordWrap(True)
        layout.addWidget(note)
        body = QHBoxLayout()
        self.list = QListWidget()
        self.list.currentRowChanged.connect(self._show)
        self.list.setMaximumWidth(280)
        body.addWidget(self.list)
        right = QVBoxLayout()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.form = QWidget()
        self.form_layout = QVBoxLayout(self.form)
        scroll.setWidget(self.form)
        right.addWidget(scroll, 1)
        self.detail = QTextEdit()
        self.detail.setReadOnly(True)
        self.detail.setMaximumHeight(140)
        right.addWidget(self.detail)
        buttons = QHBoxLayout()
        submit = QPushButton("Submit this quiz")
        submit.clicked.connect(self._submit)
        topic = QPushButton("Open a related topic")
        topic.clicked.connect(self._open)
        buttons.addWidget(submit)
        buttons.addWidget(topic)
        right.addLayout(buttons)
        body.addLayout(right, 1)
        layout.addLayout(body, 1)
        self.refresh()

    def refresh(self) -> None:
        self.rows = list(self.repo.assessments())
        self.list.blockSignals(True)
        self.list.clear()
        for row in self.rows:
            count = self.repo.question_count(row["id"])
            self.list.addItem(f"{_quiz_title(row['code'])}  ·  {count} questions")
        self.list.blockSignals(False)
        if self.rows:
            self.list.setCurrentRow(0)

    def _clear_form(self) -> None:
        while self.form_layout.count():
            item = self.form_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        self.groups = []

    def _show(self, index: int) -> None:
        self._clear_form()
        if index < 0:
            return
        row = self.rows[index]
        questions = self.repo.questions(row["id"])
        for question in questions:
            box = QGroupBox(question["prompt"])
            box.setObjectName("quizQuestion")
            group = QButtonGroup(box)
            inner = QVBoxLayout(box)
            for option in json.loads(question["options_json"]):
                button = QRadioButton(option)
                group.addButton(button)
                inner.addWidget(button)
            self.form_layout.addWidget(box)
            self.groups.append((question, group))
        self.form_layout.addStretch(1)
        self.detail.setPlainText(f"{row['description']}\n\nScope: {row['unit_scope']}\nQuestions: {len(questions)}")

    def _submit(self) -> None:
        index = self.list.currentRow()
        if index < 0 or not self.groups:
            return
        items = []
        chosen = {}
        lines = []
        for question, group in self.groups:
            key = str(question["id"])
            button = group.checkedButton()
            selected = button.text() if button is not None else ""
            chosen[key] = selected
            items.append((key, question["answer"], float(question["marks"])))
        score, maximum, detail = grade(items, chosen)
        for question, entry in zip((item[0] for item in self.groups), detail):
            mark = "Correct" if entry["correct"] else "Not this one"
            lines.append(f"{mark}. {question['prompt']}")
            if not entry["correct"]:
                lines.append(f"    Answer: {question['answer']}")
            lines.append(f"    {question['explanation']}")
            lines.append("")
        self.repo.save_result(self.rows[index]["id"], score, maximum, detail)
        header = f"Score {score:g} / {maximum:g}"
        self.detail.setPlainText(header + "\n\n" + "\n".join(lines))
        self.host.status(f"{_quiz_title(self.rows[index]['code'])}: {header}")

    def _open(self) -> None:
        index = self.list.currentRow()
        if index < 0:
            return
        topics = self.repo.mechanisms_for_outcome(self.rows[index]["code"])
        if topics:
            self.host.open_mechanism(topics[0].code)
        else:
            self.host.status("No topic is linked to this quiz.")
