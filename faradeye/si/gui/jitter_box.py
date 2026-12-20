"""A channel's jitter: the transmitter's (random, deterministic, duty-cycle distortion) and
the receiver's, each the interface's until it is set.

The same box edits a board's :class:`~faradeye.si.model.Channel` (the SI panel) and a
schematic's channel (the schematic editor): anything with the fields of ``JITTER_FIELDS``.
"""

from __future__ import annotations

from typing import Optional

from qtpy.QtCore import Signal
from qtpy.QtWidgets import QFormLayout, QGroupBox, QLabel

from faradeye.si.gui.widgets import spin
from faradeye.si.model import jitter_of
from faradeye.si.protocols import Protocol

STEP_UI = 0.005
# (field, label, maximum, shown when not set, tip)
ROWS = (
    ("tx_rj_ui", "TX random (rms)", 0.5, "interface's",
     "The transmitter's random jitter, rms (its PLL's), not peak to peak"),
    ("tx_dj_ui", "TX deterministic (p-p)", 1.0, "interface's",
     "The transmitter's bounded jitter, peak to peak (dual-Dirac), without duty-cycle "
     "distortion and without ISI: the channel's own ISI is worked out, not entered"),
    ("dcd_ui", "TX duty-cycle (p-p)", 1.0, "none",
     "The transmitter's duty-cycle distortion (even-odd jitter), peak to peak: every other "
     "edge half of it late, the ones between half of it early"),
    ("rx_rj_ui", "RX random (rms)", 0.5, "none",
     "The receiver's random sampling jitter, rms (its clock recovery's)"),
    ("rx_dj_ui", "RX deterministic (p-p)", 1.0, "none",
     "The receiver's bounded sampling jitter, peak to peak (dual-Dirac)"),
)


class JitterBox(QGroupBox):
    """Edits a channel's jitter in place; ``changed`` after each edit."""
    changed = Signal()

    def __init__(self, title: str = "Jitter", parent=None):
        super().__init__(title, parent)
        self.obj = None
        self.proto: Optional[Protocol] = None
        self.baud: Optional[float] = None
        self._loading = False
        f = QFormLayout(self)
        self.spins = {}
        for key, label, hi, blank, tip in ROWS:
            # One step under 0 is "not set", so that 0 can be set too.
            w = spin(-STEP_UI, hi, 4, " UI", STEP_UI, special=blank,
                     tip=f"{tip}. At the minimum: {blank}")
            w.valueChanged.connect(self._store)
            self.spins[key] = w
            f.addRow(label, w)
        self.lbl = QLabel()
        self.lbl.setWordWrap(True)
        self.lbl.setStyleSheet("color: #999;")
        f.addRow(self.lbl)

    def load(self, obj, proto: Protocol, baud: Optional[float] = None):
        self._loading = True
        try:
            self.obj = obj
            for key, w in self.spins.items():
                v = getattr(obj, key)
                w.setValue(w.minimum() if v is None else v)
        finally:
            self._loading = False
        self.set_protocol(proto, baud)

    def set_protocol(self, proto: Protocol, baud: Optional[float] = None):
        """The interface or the symbol rate changed (``baud`` None: the interface's)."""
        self.proto, self.baud = proto, baud
        self._describe()

    def commit(self):
        """Take a value typed but not yet left."""
        for w in self.spins.values():
            w.interpretText()

    def _describe(self):
        if self.obj is not None and self.proto is not None:
            self.lbl.setText(f"In all: {jitter_of(self.obj, self.proto, self.baud).describe()}. "
                             "It closes the statistical eye and lowers COM.")

    def _store(self, *_):
        if self._loading or self.obj is None:
            return
        for key, w in self.spins.items():
            v = w.value()
            setattr(self.obj, key, None if v < 0 else v)
        self._describe()
        self.changed.emit()
