"""Editable mechanism parameters."""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QDoubleSpinBox, QFormLayout, QLabel, QScrollArea, QWidget

from mechanismlab.data.repository import ParameterRecord


class ParameterPanel(QScrollArea):
    changed = Signal(str, float)

    def __init__(self) -> None:
        super().__init__()
        self.setWidgetResizable(True)
        self.body = QWidget()
        self.form = QFormLayout(self.body)
        self.setWidget(self.body)
        self._boxes: dict[str, QDoubleSpinBox] = {}

    def set_parameters(self, records: list[ParameterRecord]) -> None:
        while self.form.rowCount():
            self.form.removeRow(0)
        self._boxes.clear()
        if not records:
            self.form.addRow(QLabel("This view has no editable parameters."))
            return
        for record in records:
            box = QDoubleSpinBox()
            box.setRange(record.minimum, record.maximum)
            box.setSingleStep(record.step)
            box.setDecimals(0 if record.integer else 3)
            box.setValue(record.value)
            suffix = f" {record.unit}" if record.unit else ""
            box.setSuffix(suffix)
            box.setToolTip(record.description)
            box.valueChanged.connect(lambda value, key=record.key: self.changed.emit(key, float(value)))
            self._boxes[record.key] = box
            self.form.addRow(record.label, box)

    def set_values(self, values: dict[str, float]) -> None:
        for key, box in self._boxes.items():
            if key not in values:
                continue
            box.blockSignals(True)
            box.setValue(values[key])
            box.blockSignals(False)
