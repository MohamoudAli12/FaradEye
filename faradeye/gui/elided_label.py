"""A one-line label that shortens its text in the middle to fit."""

from qtpy.QtCore import Qt
from qtpy.QtGui import QPainter
from qtpy.QtWidgets import QLabel


class ElidedLabel(QLabel):
    """A one-line label that shortens its text in the middle to fit, keeping a path's end
    in view; ``text()`` is still the whole text. ``shown`` replaces the text drawn (a file
    name without its folder, say)."""

    shown = ""

    def paintEvent(self, event):
        p = QPainter(self)
        p.setPen(self.palette().color(self.foregroundRole()))
        r = self.contentsRect()
        p.drawText(r, int(Qt.AlignVCenter | Qt.AlignLeft),
                   self.fontMetrics().elidedText(self.shown or self.text(), Qt.ElideMiddle,
                                                 r.width()))

    def minimumSizeHint(self):
        hint = super().minimumSizeHint()
        hint.setWidth(60)
        return hint
