"""Experiment list and free-text observations."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QListWidget,
    QMessageBox,
    QPushButton,
    QSplitter,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from mechanismlab.core.exceptions import ValidationError
from mechanismlab.data.repository import Repository


class ExperimentsPage(QWidget):
    def __init__(self, repo: Repository, host) -> None:
        super().__init__()
        self.repo = repo
        self.host = host
        self.records = []
        layout = QVBoxLayout(self)
        split = QSplitter(Qt.Orientation.Horizontal)
        split.setChildrenCollapsible(False)
        self.list = QListWidget()
        self.list.setMinimumWidth(280)
        self.list.currentRowChanged.connect(self._show)
        split.addWidget(self.list)
        detail_box = QWidget()
        detail = QVBoxLayout(detail_box)
        self.title = QLabel("Virtual experiments")
        self.title.setObjectName("pageTitle")
        self.body = QTextEdit()
        self.body.setReadOnly(True)
        self.readings = QTextEdit()
        self.readings.setPlaceholderText("Observation")
        self.conclusion = QTextEdit()
        self.conclusion.setPlaceholderText("Conclusion")
        self.readings.setMaximumHeight(90)
        self.conclusion.setMaximumHeight(70)
        save = QPushButton("Save observation")
        save.clicked.connect(self._save)
        open_sim = QPushButton("Open the workspace")
        open_sim.clicked.connect(self._open)
        detail.addWidget(self.title)
        detail.addWidget(self.body, 1)
        detail.addWidget(QLabel("Observation"))
        detail.addWidget(self.readings)
        detail.addWidget(QLabel("Conclusion"))
        detail.addWidget(self.conclusion)
        row = QHBoxLayout()
        row.addWidget(save)
        row.addWidget(open_sim)
        detail.addLayout(row)
        split.addWidget(detail_box)
        split.setSizes([360, 720])
        layout.addWidget(split, 1)
        self.refresh()

    def refresh(self) -> None:
        self.records = self.repo.experiments()
        self.list.clear()
        for record in self.records:
            self.list.addItem(f"{record.unit_code}  ·  {record.title}  ·  {record.status}")
        if self.records:
            self.list.setCurrentRow(0)

    def _show(self, row: int) -> None:
        if row < 0 or row >= len(self.records):
            return
        record = self.records[row]
        self.title.setText(record.title)
        self.body.setPlainText(
            f"Status: {record.status}\nMechanism: {record.mechanism_name}\n\n"
            f"Objective\n{record.objective}\n\nTheory\n{record.theory}\n\nProcedure\n{record.procedure}"
        )

    def _save(self) -> None:
        row = self.list.currentRow()
        if row < 0:
            return
        record = self.records[row]
        mechanism = self.repo.mechanism(record.mechanism_code)
        parameters = {item.key: item.value for item in self.repo.parameters(mechanism.id)}
        try:
            self.repo.save_observation(record.id, parameters, self.readings.toPlainText(), self.conclusion.toPlainText())
        except ValidationError as exc:
            QMessageBox.warning(self, "Observation", str(exc))
            return
        self.readings.clear()
        self.conclusion.clear()
        self.host.status("Observation saved. Export it from Experiment Reports.")

    def _open(self) -> None:
        row = self.list.currentRow()
        if row >= 0:
            self.host.open_mechanism(self.records[row].mechanism_code)
