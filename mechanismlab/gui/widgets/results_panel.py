"""Live readouts and worked solutions."""

from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QFormLayout,
    QFrame,
    QLabel,
    QPushButton,
    QScrollArea,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from mechanismlab.core.formatting import fmt
from mechanismlab.core.solution import WorkedSolution
from mechanismlab.kinematics.frames import ScalarReadout


class ResultsPanel(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setMaximumHeight(168)
        form_host = QWidget()
        self.form = QFormLayout(form_host)
        scroll.setWidget(form_host)
        layout.addWidget(scroll)
        self.labels: dict[str, QLabel] = {}
        self.solution = QTextEdit()
        self.solution.setReadOnly(True)
        self.solution.setFontFamily("Consolas")
        layout.addWidget(self.solution, 1)
        copy = QPushButton("Copy worked solution")
        copy.clicked.connect(self._copy)
        layout.addWidget(copy)

    def show_scalars(self, rows: list[ScalarReadout]) -> None:
        wanted = [row.key for row in rows]
        if list(self.labels) != wanted:
            while self.form.rowCount():
                self.form.removeRow(0)
            self.labels.clear()
            for row in rows:
                label = QLabel("—")
                self.labels[row.key] = label
                self.form.addRow(row.label, label)
        for row in rows:
            if row.value is None:
                text = "—"
            else:
                text = f"{fmt(row.value, row.digits)} {row.unit}".strip()
            self.labels[row.key].setText(text)

    def show_solutions(self, solutions: list[WorkedSolution]) -> None:
        blocks = []
        for item in solutions:
            status = "PASS" if item.ok else "CHECK"
            blocks.append(f"[{status}] {item.as_text()}")
        self.solution.setPlainText("\n\n".join(blocks))

    def _copy(self) -> None:
        QGuiApplication.clipboard().setText(self.solution.toPlainText())
