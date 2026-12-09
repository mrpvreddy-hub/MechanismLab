"""Saved observations, CSV and the Phase 1 PDF record."""

import csv
import json
from pathlib import Path

from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from mechanismlab.core.paths import EXPORT_DIR
from mechanismlab.data.repository import Repository
from mechanismlab.reports import write_observation_pdf
from mechanismlab.reports.figures import save_report_figures


class ReportsPage(QWidget):
    def __init__(self, repo: Repository, host) -> None:
        super().__init__()
        self.repo = repo
        self.host = host
        self.records = []
        layout = QVBoxLayout(self)
        title = QLabel("Experiment reports")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        note = QLabel(
            "Export CSV for the table, or a PDF report with the mechanism drawing, the displacement graph, "
            "the equations and the observation."
        )
        note.setWordWrap(True)
        layout.addWidget(note)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["When", "Experiment", "Student", "Conclusion"])
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table, 1)
        row = QHBoxLayout()
        for label, slot in (
            ("Refresh", self.refresh),
            ("Export CSV", self._csv),
            ("Export PDF", self._pdf),
            ("Delete", self._delete),
        ):
            button = QPushButton(label)
            button.clicked.connect(slot)
            row.addWidget(button)
        layout.addLayout(row)
        self.refresh()

    def refresh(self) -> None:
        self.records = self.repo.observations()
        self.table.setRowCount(len(self.records))
        for index, record in enumerate(self.records):
            values = [record.observed_at, record.title, record.student_name, record.conclusion]
            for column, value in enumerate(values):
                self.table.setItem(index, column, QTableWidgetItem(value))
        if not self.records:
            self.host.status("No observations saved yet.")

    def _selected(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self.records):
            QMessageBox.information(self, "Reports", "Select an observation first.")
            return None
        return self.records[row]

    def _csv(self) -> None:
        if not self.records:
            QMessageBox.information(self, "Reports", "There are no observations to export.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export observations", str(EXPORT_DIR / "observations.csv"), "CSV (*.csv)")
        if not path:
            return
        with Path(path).open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["id", "when", "experiment", "student", "parameters", "observation", "conclusion"])
            for record in self.records:
                writer.writerow(
                    [
                        record.id,
                        record.observed_at,
                        record.title,
                        record.student_name,
                        record.parameters_json,
                        record.readings,
                        record.conclusion,
                    ]
                )
        self.host.status(f"Observations exported to {path}")

    def _pdf(self) -> None:
        record = self._selected()
        if record is None:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Export PDF", str(EXPORT_DIR / f"observation-{record.id}.pdf"), "PDF (*.pdf)"
        )
        if not path:
            return
        parameters = json.dumps(json.loads(record.parameters_json), indent=2, ensure_ascii=False)
        experiment = next(item for item in self.repo.experiments() if item.id == record.experiment_id)
        mechanism = self.repo.mechanism(experiment.mechanism_code)
        parameters_dict = {item.key: item.value for item in self.repo.parameters(mechanism.id)}
        figure_dir = EXPORT_DIR / f"report-{record.id}"
        diagram, graph = save_report_figures(figure_dir, mechanism.code, parameters_dict)
        write_observation_pdf(
            Path(path),
            {
                "student": record.student_name,
                "title": record.title,
                "observed_at": record.observed_at,
                "objective": experiment.objective,
                "procedure": experiment.procedure,
                "equations": mechanism.learning.get("governing_equations", ""),
                "parameters": parameters,
                "readings": record.readings,
                "conclusion": record.conclusion or "—",
                "diagram": "" if diagram is None else str(diagram),
                "graph": "" if graph is None else str(graph),
            },
        )
        self.host.status(f"PDF saved to {path}")

    def _delete(self) -> None:
        record = self._selected()
        if record is None:
            return
        answer = QMessageBox.question(self, "Delete observation", "Delete the selected observation?")
        if answer != QMessageBox.StandardButton.Yes:
            return
        self.repo.delete_observation(record.id)
        self.refresh()
