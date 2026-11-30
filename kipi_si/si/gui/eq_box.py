"""A channel's equaliser: automatic (the best of its interface's), manual, or none.

The same box edits a board's :class:`~kipi_si.si.model.Channel` (the SI panel) and a
schematic's channel (the schematic editor): anything with ``eq_mode``, ``eq_ffe``,
``eq_ctle_db`` and ``eq_dfe_taps``.
"""

from __future__ import annotations

from typing import Optional, Sequence

from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QComboBox, QDoubleSpinBox, QFormLayout, QGroupBox, QLabel,
                            QLineEdit, QSpinBox)

from kipi_si.si.model import EQ_MODES
from kipi_si.si.protocols import Protocol


def taps_text(taps: Sequence[float]) -> str:
    return ", ".join(f"{c:+.3f}" for c in taps)


def parse_taps(text: str) -> Optional[tuple]:
    """FFE taps from "−0.1, 0.75, −0.15" (commas or spaces); () for blank, None if bad."""
    bits = [b for b in text.replace(";", ",").replace(" ", ",").split(",") if b.strip()]
    try:
        taps = tuple(float(b.replace("−", "-")) for b in bits)
    except ValueError:
        return None
    if taps and not any(taps):
        return None
    return taps


def describe_auto(p: Protocol) -> str:
    """What the automatic equaliser searches for interface ``p``."""
    bits = []
    if len(p.ffe_presets) > 1:
        bits.append(f"{len(p.ffe_presets)} TX FFE presets")
    lo, hi = sorted(p.ctle_range_db)
    if (lo, hi) != (0.0, 0.0):
        bits.append(f"CTLE DC gain {hi:g} to {lo:g} dB")
    if p.dfe_taps:
        bits.append(f"a {p.dfe_taps}-tap DFE")
    if not bits:
        return f"{p.label} has no equaliser: automatic is none. Pick Manual to set one."
    return "Tries " + ", ".join(bits) + " for the most open eye."


def describe(obj) -> str:
    """A short summary of ``obj``'s equaliser, for a table cell or a block on the sheet."""
    mode = getattr(obj, "eq_mode", "auto")
    if mode == "off":
        return "none"
    if mode == "auto":
        return "auto"
    from kipi_si.si.eye import make_equalizer
    return make_equalizer(obj.eq_ffe, obj.eq_ctle_db, obj.eq_dfe_taps).describe()


class EqualizerBox(QGroupBox):
    """Edits a channel's equaliser in place; ``changed`` after each edit."""
    changed = Signal()

    def __init__(self, title: str = "Equaliser", parent=None):
        super().__init__(title, parent)
        self.obj = None
        self.proto: Optional[Protocol] = None
        self._loading = False
        f = QFormLayout(self)
        self.cmb_mode = QComboBox()
        for key, text in EQ_MODES:
            self.cmb_mode.addItem(text, key)
        self.cmb_mode.setToolTip("Automatic: try the interface's transmitter presets and "
                                 "receiver CTLE gains (with its DFE) for the most open eye. "
                                 "Manual: the taps and gains below. None: the raw channel")
        f.addRow("Equaliser", self.cmb_mode)
        self.lbl = QLabel()
        self.lbl.setWordWrap(True)
        self.lbl.setStyleSheet("color: #999;")
        f.addRow(self.lbl)
        self.cmb_preset = QComboBox()
        self.cmb_preset.setToolTip("Fill the FFE taps from one of the interface's "
                                   "transmitter presets")
        f.addRow("TX preset", self.cmb_preset)
        self.ed_ffe = QLineEdit()
        self.ed_ffe.setPlaceholderText("none (a single tap of 1)")
        self.ed_ffe.setToolTip("The transmitter's FFE taps in bit order, pre-cursors first, "
                               "comma separated, e.g. −0.1, 0.75, −0.15. The largest is the "
                               "main cursor. Keep |c| summing to 1 to hold the swing")
        f.addRow("TX FFE taps", self.ed_ffe)
        self.spin_ctle = QDoubleSpinBox()
        self.spin_ctle.setRange(-30.0, 0.0)
        self.spin_ctle.setDecimals(1)
        self.spin_ctle.setSingleStep(0.5)
        self.spin_ctle.setSuffix(" dB")
        self.spin_ctle.setSpecialValueText("off (0 dB)")
        self.spin_ctle.setKeyboardTracking(False)
        self.spin_ctle.setToolTip("The receiver CTLE's DC gain, IEEE 802.3's form: −9 dB "
                                  "peaks the Nyquist frequency by 9 dB over DC")
        f.addRow("RX CTLE DC gain", self.spin_ctle)
        self.spin_dfe = QSpinBox()
        self.spin_dfe.setRange(0, 20)
        self.spin_dfe.setSpecialValueText("off")
        self.spin_dfe.setKeyboardTracking(False)
        self.spin_dfe.setToolTip("The receiver's DFE taps: each cancels one post-cursor")
        f.addRow("RX DFE taps", self.spin_dfe)
        self.manual_rows = [self.cmb_preset, self.ed_ffe, self.spin_ctle, self.spin_dfe]
        self.form = f
        self.cmb_mode.currentIndexChanged.connect(self._store)
        self.cmb_preset.activated.connect(self._preset)
        self.ed_ffe.editingFinished.connect(self._store)
        self.spin_ctle.valueChanged.connect(self._store)
        self.spin_dfe.valueChanged.connect(self._store)

    def load(self, obj, proto: Protocol):
        self._loading = True
        try:
            self.obj = obj
            self.set_protocol(proto)
            self.cmb_mode.setCurrentIndex(max(self.cmb_mode.findData(obj.eq_mode), 0))
            self.ed_ffe.setText(taps_text(obj.eq_ffe))
            self.spin_ctle.setValue(obj.eq_ctle_db)
            self.spin_dfe.setValue(obj.eq_dfe_taps)
        finally:
            self._loading = False
        self._show()

    def set_protocol(self, proto: Protocol):
        """The interface changed: its presets and what automatic tries."""
        loading, self._loading = self._loading, True
        try:
            self.proto = proto
            self.cmb_preset.clear()
            self.cmb_preset.addItem("pick one…", None)
            for i, taps in enumerate(proto.ffe_presets):
                self.cmb_preset.addItem(f"P{i}: {taps_text(taps)}", tuple(taps))
            self.cmb_preset.setEnabled(len(proto.ffe_presets) > 1)
        finally:
            self._loading = loading
        self._show()

    def _show(self):
        manual = self.cmb_mode.currentData() == "manual"
        for w in self.manual_rows:
            if hasattr(self.form, "setRowVisible"):
                self.form.setRowVisible(w, manual)
            else:
                w.setVisible(manual)
        mode = self.cmb_mode.currentData()
        if mode == "auto" and self.proto is not None:
            self.lbl.setText(describe_auto(self.proto))
        elif mode == "off":
            self.lbl.setText("No equaliser: the eyes are the raw channel's.")
        else:
            self.lbl.setText("The solve's log names what Automatic picked, to start from.")

    def _preset(self, i: int):
        taps = self.cmb_preset.itemData(i)
        if taps:
            self.ed_ffe.setText(taps_text(taps))
            self._store()
        self.cmb_preset.setCurrentIndex(0)

    def _store(self, *_):
        self._show()
        taps = parse_taps(self.ed_ffe.text())
        self.ed_ffe.setStyleSheet("" if taps is not None else "color: #ff6060;")
        if self._loading or self.obj is None:
            return
        o = self.obj
        o.eq_mode = self.cmb_mode.currentData() or "auto"
        if taps is not None:
            o.eq_ffe = taps
        o.eq_ctle_db = self.spin_ctle.value()
        o.eq_dfe_taps = self.spin_dfe.value()
        self.changed.emit()
