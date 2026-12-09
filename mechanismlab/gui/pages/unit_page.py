"""One syllabus unit, grouped by module."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from mechanismlab.data.repository import Repository


class UnitPage(QWidget):
    def __init__(self, repo: Repository, host, unit_code: str) -> None:
        super().__init__()
        self.repo = repo
        self.host = host
        self.unit_code = unit_code
        layout = QVBoxLayout(self)
        self.title = QLabel(unit_code)
        self.title.setObjectName("pageTitle")
        self.summary = QLabel()
        self.summary.setWordWrap(True)
        layout.addWidget(self.title)
        layout.addWidget(self.summary)
        search_row = QHBoxLayout()
        search_row.addWidget(QLabel("Find"))
        self.search = QLineEdit()
        self.search.setPlaceholderText("Type part of a mechanism name")
        self.search.textChanged.connect(self._filter)
        search_row.addWidget(self.search)
        layout.addLayout(search_row)
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Topic", "Syllabus wording", "Status", "Phase", "Mobility"])
        self.tree.itemDoubleClicked.connect(self._open)
        layout.addWidget(self.tree, 1)
        hint = QLabel("Double-click a topic to open its workspace. A topic stays 'Not started' until its model and tests exist.")
        hint.setWordWrap(True)
        layout.addWidget(hint)
        self.refresh()

    def refresh(self) -> None:
        unit = next(item for item in self.repo.units() if item.code == self.unit_code)
        self.title.setText(f"Unit {unit.number}  ·  {unit.title}")
        self.summary.setText(f"{unit.summary}  Course outcomes: {unit.outcomes}.")
        self.tree.clear()
        modules: dict[str, QTreeWidgetItem] = {}
        for mechanism in self.repo.mechanisms(self.unit_code):
            parent = modules.get(mechanism.module_name)
            if parent is None:
                parent = QTreeWidgetItem([mechanism.module_name])
                parent.setFirstColumnSpanned(True)
                self.tree.addTopLevelItem(parent)
                modules[mechanism.module_name] = parent
            mobility = "—" if mechanism.dof is None else str(mechanism.dof)
            child = QTreeWidgetItem(
                [
                    mechanism.name,
                    mechanism.syllabus_name,
                    "Not started",
                    str(mechanism.phase),
                    mobility,
                ]
            )
            child.setData(0, Qt.ItemDataRole.UserRole, mechanism.code)
            parent.addChild(child)
        self.tree.expandAll()
        self.tree.resizeColumnToContents(0)
        self._filter(self.search.text())

    def _filter(self, text: str) -> None:
        needle = text.strip().lower()
        for index in range(self.tree.topLevelItemCount()):
            parent = self.tree.topLevelItem(index)
            visible_child = False
            for child_index in range(parent.childCount()):
                child = parent.child(child_index)
                haystack = " ".join(child.text(column) for column in range(4)).lower()
                show = needle in haystack
                child.setHidden(not show)
                visible_child = visible_child or show
            parent.setHidden(not visible_child)

    def _open(self, item: QTreeWidgetItem) -> None:
        code = item.data(0, Qt.ItemDataRole.UserRole)
        if code:
            self.host.open_mechanism(code)
