"""A channel's equaliser: its stages (TX FFE, RX CTLE, RX DFE) each on or off, their
values auto-tuned for the interface or set by hand.

The same box edits a board's :class:`~faradeye.si.model.Channel` (the SI panel) and a
schematic's channel (the schematic editor): anything with the fields of ``EQ_FIELDS``.
"""

from __future__ import annotations

from typing import Optional, Sequence

from qtpy.QtCore import Signal
from qtpy.QtWidgets import (QCheckBox, QComboBox, QDoubleSpinBox, QFormLayout, QGroupBox,
                            QHBoxLayout, QLabel, QLineEdit, QSpinBox, QWidget)

from faradeye.si.model import EQ_MODES, EQ_STAGES, active_eq_stages, protocol_eq_stages
from faradeye.si.protocols import Protocol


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


def describe_auto(p: Protocol, on: Sequence[str]) -> str:
    """What auto-tuning searches for interface ``p`` with stages ``on``."""
    bits = []
    if "ffe" in on:
        bits.append(f"{len(p.ffe_presets)} TX FFE presets")
    if "ctle" in on:
        lo, hi = sorted(p.ctle_range_db)
        bits.append(f"CTLE DC gain {hi:g} to {lo:g} dB")
    if "dfe" in on:
        bits.append(f"a {p.dfe_taps}-tap DFE")
    if not bits:
        return "No stage on: the eyes are the raw channel's."
    return "Tries " + ", ".join(bits) + " for the most open eye."


def describe(obj, p: Protocol) -> str:
    """A short summary of ``obj``'s equaliser on interface ``p``, for a table cell or a
    block on the sheet."""
    on = active_eq_stages(obj, p)
    if not on:
        return "none"
    names = " + ".join(n.split()[-1] for k, n in EQ_STAGES if k in on)
    if obj.eq_mode != "manual":
        return f"auto: {names}"
    from faradeye.si.eye import make_equalizer
    return make_equalizer(obj.eq_ffe if "ffe" in on else (),
                          obj.eq_ctle_db if "ctle" in on else 0.0,
                          obj.eq_dfe_taps if "dfe" in on else 0).describe()


class EqualizerBox(QGroupBox):
    """Edits a channel's equaliser in place; ``changed`` after each edit."""
    changed = Signal()

    def __init__(self, title: str = "Equaliser", parent=None):
        super().__init__(title, parent)
        self.obj = None
        self.proto: Optional[Protocol] = None
        self._loading = False
        f = QFormLayout(self)
        row = QWidget()
        h = QHBoxLayout(row)
        h.setContentsMargins(0, 0, 0, 0)
        self.chk_stage = {}
        for key, text in EQ_STAGES:
            c = QCheckBox(text)
            self.chk_stage[key] = c
            h.addWidget(c)
            c.toggled.connect(self._store)
        h.addStretch(1)
        f.addRow("Stages", row)
        self.cmb_mode = QComboBox()
        for key, text in EQ_MODES:
            self.cmb_mode.addItem(text, key)
        self.cmb_mode.setToolTip("Auto-tuned: try the interface's transmitter presets and "
                                 "receiver CTLE gains (with its DFE) for the most open eye. "
                                 "Set values myself: the taps and gains below")
        f.addRow("Values", self.cmb_mode)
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
        # Each stage's fields, shown when its values are set by hand.
        self.stage_rows = {"ffe": [self.cmb_preset, self.ed_ffe], "ctle": [self.spin_ctle],
                           "dfe": [self.spin_dfe]}
        self.form = f
        self.cmb_mode.currentIndexChanged.connect(self._mode_changed)
        self.cmb_preset.activated.connect(self._preset)
        self.ed_ffe.editingFinished.connect(self._store)
        self.spin_ctle.valueChanged.connect(self._store)
        self.spin_dfe.valueChanged.connect(self._store)

    def load(self, obj, proto: Protocol):
        self._loading = True
        try:
            self.obj = obj
            for key, c in self.chk_stage.items():
                c.setChecked(key in obj.eq_stages)
            self.set_protocol(proto)
            self.cmb_mode.setCurrentIndex(max(self.cmb_mode.findData(obj.eq_mode), 0))
            self.ed_ffe.setText(taps_text(obj.eq_ffe))
            self.spin_ctle.setValue(obj.eq_ctle_db)
            self.spin_dfe.setValue(obj.eq_dfe_taps)
        finally:
            self._loading = False
        self._show()

    def commit(self):
        """Take taps typed but not yet left."""
        self.ed_ffe.editingFinished.emit()

    def set_protocol(self, proto: Protocol):
        """The interface changed: the stages it defines, its presets, what auto tries."""
        loading, self._loading = self._loading, True
        try:
            self.proto = proto
            has = protocol_eq_stages(proto)
            for key, c in self.chk_stage.items():
                c.setEnabled(key in has)
                c.setToolTip("" if key in has else f"{proto.label} has no {c.text()}")
            self.cmb_preset.clear()
            self.cmb_preset.addItem("pick one…", None)
            for i, taps in enumerate(proto.ffe_presets):
                self.cmb_preset.addItem(f"P{i}: {taps_text(taps)}", tuple(taps))
        finally:
            self._loading = loading
        self._show()

    def stages_on(self) -> tuple:
        """The stages ticked that the interface defines."""
        return tuple(k for k, c in self.chk_stage.items() if c.isChecked() and c.isEnabled())

    def _show(self):
        manual = self.cmb_mode.currentData() == "manual"
        on = self.stages_on()
        self.cmb_mode.setEnabled(bool(on))
        for key, rows in self.stage_rows.items():
            for w in rows:
                vis = manual and key in on
                if hasattr(self.form, "setRowVisible"):
                    self.form.setRowVisible(w, vis)
                else:
                    w.setVisible(vis)
        if self.proto is not None and not protocol_eq_stages(self.proto):
            self.lbl.setText(f"{self.proto.label} has no equaliser: the eyes are the raw "
                             "channel's.")
        elif not on or not manual:
            self.lbl.setText(describe_auto(self.proto, on) if self.proto is not None else "")
        else:
            self.lbl.setText("The solve's log names what auto-tuning picked, to start from.")

    def _mode_changed(self, *_):
        # Setting values by hand: start the DFE at the interface's taps.
        if (not self._loading and self.cmb_mode.currentData() == "manual"
                and self.proto is not None and self.spin_dfe.value() == 0):
            self._loading = True
            self.spin_dfe.setValue(self.proto.dfe_taps)
            self._loading = False
        self._store()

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
        # A greyed stage keeps its tick, for an interface that has it.
        o.eq_stages = tuple(k for k, c in self.chk_stage.items() if c.isChecked())
        if taps is not None:
            o.eq_ffe = taps
        o.eq_ctle_db = self.spin_ctle.value()
        o.eq_dfe_taps = self.spin_dfe.value()
        self.changed.emit()
