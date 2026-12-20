"""Picks a buffer's IBIS model: the file, its [Model], the component pin and the corner.
Used by a board channel's buffers and by a schematic's drivers and receivers."""

from __future__ import annotations

import html
from pathlib import Path
from typing import Dict

from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QComboBox, QFileDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit,
                            QPushButton, QWidget)

from faradeye.si import ibis
from faradeye.si.model import CORNERS


class IbisPicker(QWidget):
    """The IBIS fields of a :class:`faradeye.si.model.Buffer` (its ``IBIS_FIELDS``)."""
    changed = Signal()

    def __init__(self, driver: bool, parent=None):
        super().__init__(parent)
        self.driver = driver
        self._loading = False
        f = QFormLayout(self)
        f.setContentsMargins(0, 0, 0, 0)
        self.ed_file = QLineEdit()
        self.ed_file.setPlaceholderText("an .ibs file")
        b = QPushButton("…")
        b.setMaximumWidth(30)
        b.setToolTip("Pick the IBIS file")
        b.clicked.connect(self._browse)
        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(self.ed_file, 1)
        row.addWidget(b)
        f.addRow("IBIS file", row)
        self.cmb_model = QComboBox()
        self.cmb_model.setToolTip("The [Model] in the file")
        f.addRow("IBIS model", self.cmb_model)
        self.ed_pin = QLineEdit()
        self.ed_pin.setPlaceholderText("package's own R/L/C")
        self.ed_pin.setToolTip("The component pin, for its own package R, L and C; blank for "
                               "the [Package]'s")
        f.addRow("Pin", self.ed_pin)
        self.cmb_corner = QComboBox()
        for key, text in CORNERS:
            self.cmb_corner.addItem(text, key)
        f.addRow("Corner", self.cmb_corner)
        self.info = QLabel()
        self.info.setWordWrap(True)
        self.info.setStyleSheet("color: #999;")
        f.addRow(self.info)
        for w in (self.cmb_model, self.cmb_corner):
            w.currentIndexChanged.connect(self._emit)
        self.ed_file.editingFinished.connect(self._file_changed)
        self.ed_pin.editingFinished.connect(self._emit)

    def values(self) -> Dict[str, str]:
        """The choice, by the buffer's field names."""
        return {"ibis_file": self.ed_file.text().strip(),
                "ibis_model": self.cmb_model.currentData() or "",
                "ibis_pin": self.ed_pin.text().strip(),
                "corner": self.cmb_corner.currentData()}

    def load(self, values: Dict[str, str]):
        self._loading = True
        try:
            self.ed_file.setText(values["ibis_file"])
            self._fill_models(values["ibis_model"])
            self.ed_pin.setText(values["ibis_pin"])
            self.cmb_corner.setCurrentIndex(max(self.cmb_corner.findData(values["corner"]), 0))
        finally:
            self._loading = False

    def _emit(self, *_):
        if not self._loading:
            self.changed.emit()

    def _browse(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "IBIS file", str(Path(self.ed_file.text()).parent),
            "IBIS models (*.ibs *.IBS);;All files (*)")
        if path:
            self.ed_file.setText(path)
            self._file_changed()

    def _file_changed(self):
        loading, self._loading = self._loading, True
        try:
            self._fill_models(self.cmb_model.currentData() or "")
        finally:
            self._loading = loading
        self._emit()

    def _fill_models(self, want: str):
        """List the file's models and pick ``want``, else the first that fits this end."""
        self.cmb_model.clear()
        self.info.setText("")
        path = self.ed_file.text().strip()
        if not path:
            return
        try:
            f = ibis.read(path)
        except Exception as e:  # noqa: BLE001 - shown, not raised: the user picks again
            self.info.setText(f'<span style="color:#ff7070">{html.escape(str(e))}</span>')
            if want:                        # kept: the file may only be missing for now
                self.cmb_model.addItem(want, want)
            return
        for name, m in f.models.items():
            self.cmb_model.addItem(f"{name} ({m.model_type})" if m.model_type else name, name)
        self.info.setText(html.escape(
            f"{f.component or Path(path).name}"
            + (f" by {f.manufacturer}" if f.manufacturer else "")
            + f": {len(f.models)} model(s), {len(f.pins)} pin(s)"))
        fits = next((n for n, m in f.models.items() if m.is_driver or not self.driver), "")
        self.cmb_model.setCurrentIndex(
            max(self.cmb_model.findData(want if want in f.models else fits), 0))
