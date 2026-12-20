"""Small widgets the signal integrity panels and boxes share."""

from __future__ import annotations

from typing import Optional

from qtpy.QtWidgets import QDoubleSpinBox


def spin(lo, hi, decimals, suffix, step=None, special: Optional[str] = None,
         tip: str = "") -> QDoubleSpinBox:
    s = QDoubleSpinBox()
    s.setRange(lo, hi)
    s.setDecimals(decimals)
    s.setSuffix(suffix)
    if step:
        s.setSingleStep(step)
    if special:
        s.setSpecialValueText(special)     # shown at the minimum: "use the interface's"
    s.setToolTip(tip)
    s.setKeyboardTracking(False)
    return s
