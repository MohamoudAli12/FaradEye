"""Cards: rounded panels headed by a coloured badge, a title and a line under it, as on
the start screen and the board window's panels; and folding a dock away.

A folded side dock becomes a :class:`Rail`, a thin strip with its open button, a badge per
section and its name down the side; a folded bottom dock becomes a :class:`FoldedBar`, one
line with its last message. :class:`DockFold` swaps a dock between its :class:`PanelHeader`
and the folded widget, and keeps whether it was folded for the next start.
"""

from __future__ import annotations

from typing import Callable, Optional, Union

from qtpy.QtCore import QObject, QSize, Qt, Signal
from qtpy.QtGui import QColor, QPainter, QPalette
from qtpy.QtWidgets import (QDockWidget, QFrame, QHBoxLayout, QLabel, QMainWindow,
                            QSizePolicy, QToolButton, QVBoxLayout, QWidget)

from faradeye.gui.elided_label import ElidedLabel
from faradeye.gui.user_settings import user_settings

#: A colour, or what gives it each time it is painted (a mode's colour, say).
Color = Union[str, Callable[[], str]]


def _color(c: Color) -> QColor:
    return QColor(c() if callable(c) else c)


class Badge(QWidget):
    """A rounded square in ``color``, faint on the window's, with ``icon`` in it. Painted
    from the palette each time, so it follows a theme switch (and ``color``, if given as
    a function, a mode switch: call ``update()``)."""

    def __init__(self, color: Color, icon: str, size: int, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.color, self.icon_name, self.side = color, icon, size
        self.setFixedSize(size, size)

    def paintEvent(self, event):
        from faradeye.gui import icons, theme
        col = _color(self.color)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(theme.mix(self.palette().color(QPalette.Window), col, 0.22))
        p.drawRoundedRect(self.rect(), self.side / 4, self.side / 4)
        side = self.side * 11 // 20
        off = (self.side - side) // 2
        icons.icon(self.icon_name, col.name()).paint(p, off, off, side, side)
        p.end()


class Card(QFrame):
    """A rounded panel."""

    def __init__(self, parent: QWidget, radius: int = 12):
        super().__init__(parent)
        self.setObjectName("card")
        self.setStyleSheet(f"QFrame#card {{ background: palette(base); "
                           f"border: 1px solid palette(mid); border-radius: {radius}px; }}")


def dim_label(text: str, parent: Optional[QWidget] = None, wrap: bool = False) -> QLabel:
    """A label in the palette's quiet text colour."""
    lab = QLabel(text, parent)
    lab.setStyleSheet("color: palette(placeholder-text);")
    lab.setWordWrap(wrap)
    return lab


def bold_label(text: str, size: float = 1.0, parent: Optional[QWidget] = None) -> QLabel:
    """A bold label, ``size`` times the usual font."""
    lab = QLabel(text, parent)
    f = lab.font()
    f.setPointSizeF(f.pointSizeF() * size)
    f.setBold(True)
    lab.setFont(f)
    return lab


def fold_button(icon: str, tip: str, parent: QWidget) -> QToolButton:
    """A small square button that folds a panel away or opens it again."""
    from faradeye.gui import icons
    b = QToolButton(parent)
    icons.attach(b, icon)
    b.setToolTip(tip)
    b.setAutoRaise(True)
    b.setCursor(Qt.PointingHandCursor)
    b.setIconSize(QSize(16, 16))
    b.setFixedSize(28, 28)
    return b


class PanelHeader(QWidget):
    """A dock's title bar as a card's head: badge, title (the dock's window title, kept in
    step), a line under it, widgets added on the right, and the button that folds it."""

    def __init__(self, dock: QDockWidget, icon: str, color: Color, fold_icon: str,
                 subtitle: Union[str, QLabel] = ""):
        super().__init__(dock)
        self.setObjectName("panel_header")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(10, 8, 6, 8)
        lay.setSpacing(10)
        self.badge = Badge(color, icon, 30, self)
        lay.addWidget(self.badge)
        col = QVBoxLayout()
        col.setSpacing(0)
        self.title = bold_label(dock.windowTitle(), 1.1, self)
        dock.windowTitleChanged.connect(self.title.setText)
        if isinstance(subtitle, QLabel):
            self.subtitle = subtitle
            subtitle.setParent(self)
            subtitle.setStyleSheet("color: palette(placeholder-text);")
        else:
            self.subtitle = dim_label(subtitle, self)
        self.subtitle.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        col.addWidget(self.title)
        col.addWidget(self.subtitle)
        lay.addLayout(col, 1)
        self.extras = QHBoxLayout()
        self.extras.setSpacing(6)
        lay.addLayout(self.extras)
        self.btn_fold = fold_button(fold_icon, f"Fold the {dock.windowTitle()} panel away",
                                    self)
        dock.windowTitleChanged.connect(
            lambda t: self.btn_fold.setToolTip(f"Fold the {t} panel away"))
        lay.addWidget(self.btn_fold)

    def add(self, widget: QWidget, stretch: int = 0) -> None:
        """Put ``widget`` on the right, before the fold button."""
        self.extras.addWidget(widget, stretch)

    def paintEvent(self, event):
        pal = self.palette()
        p = QPainter(self)
        from faradeye.gui import theme
        line = theme.mix(pal.color(QPalette.Window), pal.color(QPalette.WindowText), 0.16)
        p.setPen(line)
        p.drawLine(0, self.height() - 1, self.width(), self.height() - 1)
        p.end()


class _VerticalLabel(QWidget):
    """Text running down the side, read with the head tilted right."""

    def __init__(self, text: str, parent: QWidget):
        super().__init__(parent)
        self.text = text
        f = self.font()
        f.setBold(True)
        self.setFont(f)
        fm = self.fontMetrics()
        self.setFixedSize(fm.height() + 4, fm.horizontalAdvance(text) + 8)

    def set_text(self, text: str) -> None:
        self.text = text
        self.setFixedHeight(self.fontMetrics().horizontalAdvance(text) + 8)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setPen(self.palette().color(QPalette.PlaceholderText))
        p.translate(self.width() - 3, 4)
        p.rotate(90)
        p.drawText(0, 0, self.height(), self.width(), Qt.AlignLeft | Qt.AlignVCenter, self.text)
        p.end()


class Rail(QWidget):
    """A folded side dock: the button that opens it, a badge per section (clicking one
    opens the dock at it), and the dock's name down the side."""

    WIDTH = 44

    def __init__(self, dock: QDockWidget, open_icon: str, color: Color):
        super().__init__(dock)
        self.color = color
        self.setFixedWidth(self.WIDTH)
        self._lay = QVBoxLayout(self)
        self._lay.setContentsMargins(0, 8, 0, 8)
        self._lay.setSpacing(10)
        self.btn_open = fold_button(open_icon, f"Open the {dock.windowTitle()} panel", self)
        self._lay.addWidget(self.btn_open, 0, Qt.AlignHCenter)
        self._sections = QVBoxLayout()
        self._sections.setSpacing(8)
        self._lay.addLayout(self._sections)
        self._lay.addSpacing(6)
        self.name = _VerticalLabel(dock.windowTitle(), self)
        dock.windowTitleChanged.connect(self.name.set_text)
        dock.windowTitleChanged.connect(
            lambda t: self.btn_open.setToolTip(f"Open the {t} panel"))
        self._lay.addWidget(self.name, 0, Qt.AlignHCenter)
        self._lay.addStretch(1)
        self.badges = []

    def add(self, icon: str, tip: str, clicked: Callable[[], None]) -> QToolButton:
        """A section's badge, which runs ``clicked``."""
        b = QToolButton(self)
        b.setAutoRaise(True)
        b.setToolTip(tip)
        b.setCursor(Qt.PointingHandCursor)
        b.setFixedSize(32, 32)
        badge = Badge(self.color, icon, 28, b)
        badge.move(2, 2)
        badge.setAttribute(Qt.WA_TransparentForMouseEvents)
        b.clicked.connect(clicked)
        self._sections.addWidget(b, 0, Qt.AlignHCenter)
        self.badges.append(badge)
        return b

    def sizeHint(self):
        return QSize(self.WIDTH, super().sizeHint().height())


class FoldedBar(QWidget):
    """A folded bottom dock: its name, its last message, widgets added on the right and
    the button that opens it."""

    def __init__(self, dock: QDockWidget, open_icon: str = "fold_up"):
        super().__init__(dock)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 4, 6, 4)
        lay.setSpacing(10)
        self.name = bold_label(dock.windowTitle(), 1.0, self)
        lay.addWidget(self.name)
        self.message = ElidedLabel("", self)
        self.message.setStyleSheet("color: palette(placeholder-text);")
        self.message.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        lay.addWidget(self.message, 1)
        self.extras = QHBoxLayout()
        lay.addLayout(self.extras)
        self.btn_open = fold_button(open_icon, f"Open the {dock.windowTitle()} panel", self)
        lay.addWidget(self.btn_open)

    def add(self, widget: QWidget) -> None:
        self.extras.addWidget(widget)


class DockFold(QObject):
    """Folds ``dock`` to ``folded`` (a :class:`Rail` or :class:`FoldedBar`) and opens it
    back to ``header``; kept in QSettings under the dock's object name.

    The folded widget takes the title bar's place, and an empty widget the contents': a
    hidden contents would count as no size at all, and Qt would shrink the dock to its title
    bar's width. Open, ``dock.widget()`` is the contents again."""

    toggled = Signal(bool)

    def __init__(self, window: QMainWindow, dock: QDockWidget, header: PanelHeader,
                 folded: QWidget, open_size: int):
        super().__init__(dock)
        self.window, self.dock, self.header, self.folded_widget = window, dock, header, folded
        self.across = Qt.Vertical if isinstance(folded, FoldedBar) else Qt.Horizontal
        self.open_size = open_size           # the dock's width (height for a bar) when open
        self.folded = False
        self._min = self._max = 0
        self.contents: Optional[QWidget] = None     # the dock's contents, while folded
        self._blank = QWidget(dock)
        self._blank.hide()
        dock.setTitleBarWidget(header)
        folded.hide()
        header.btn_fold.clicked.connect(lambda: self.fold(True))
        folded.btn_open.clicked.connect(lambda: self.fold(False))

    @property
    def _key(self) -> str:
        return f"view/folded/{self.dock.objectName()}"

    def restore(self) -> None:
        """Fold the dock if it was folded when the window closed last."""
        if str(user_settings().value(self._key, "false")).lower() == "true":
            self.fold(True)

    def _size(self) -> int:
        return self.dock.height() if self.across == Qt.Vertical else self.dock.width()

    def fold(self, on: bool) -> None:
        """Fold the dock away (``on``) or open it again."""
        if on == self.folded:
            return
        d = self.dock
        if on and d.isFloating():
            d.setFloating(False)
        vertical = self.across == Qt.Vertical
        if on:
            if d.isVisible() and self._size() > 60:
                self.open_size = self._size()
            self._min = d.minimumHeight() if vertical else d.minimumWidth()
            self._max = d.maximumHeight() if vertical else d.maximumWidth()
            self.header.hide()
            self.contents = d.widget()
            d.setWidget(self._blank)
            self._blank.show()
            self.contents.hide()
            d.setTitleBarWidget(self.folded_widget)
            self.folded_widget.show()
            hint = self.folded_widget.sizeHint()
            if vertical:
                d.setFixedHeight(max(hint.height(), 40))
            else:
                d.setFixedWidth(hint.width())
        else:
            self.folded_widget.hide()
            d.setTitleBarWidget(self.header)
            self.header.show()
            self._blank.hide()
            d.setWidget(self.contents)
            self.contents.show()
            self.contents = None
            if vertical:
                d.setMinimumHeight(self._min)
                d.setMaximumHeight(self._max)
            else:
                d.setMinimumWidth(self._min)
                d.setMaximumWidth(self._max)
            self.window.resizeDocks([d], [self.open_size], self.across)
        self.folded = on
        user_settings().setValue(self._key, on)
        self.toggled.emit(on)
