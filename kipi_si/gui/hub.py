"""The start screen of KiPI-SI on its own: a Schematic card and a Board card, the files
of each opened lately, and examples to open in one click.

The start screen stays open while you work, so you can open as many schematic and board
windows as you like, all in this one process. Closing it while any of them is open only
hides it; KiPI-SI quits when its last window closes. Starting KiPI-SI again, or Start screen
in a board or schematic window, brings it back.

The KiCad plugin has no start screen: KiCad's button opens the board in the PCB editor.
"""

from __future__ import annotations

import datetime as _dt
import logging
from pathlib import Path
from typing import Callable, List, Optional, Tuple

from qtpy.QtCore import QEvent, QSize, Qt
from qtpy.QtGui import QColor, QPainter, QPalette, QPixmap
from qtpy.QtWidgets import (QApplication, QFrame, QGridLayout, QHBoxLayout, QLabel,
                            QListWidget, QListWidgetItem, QMessageBox, QPushButton,
                            QSizePolicy, QToolButton, QVBoxLayout, QWidget)

from kipi_si import __version__
from kipi_si.gui.elided_label import ElidedLabel

log = logging.getLogger(__name__)

_hub: Optional["Hub"] = None
#: Makes a board window's InstalledTool (KiCad's part models, ...): set by the entry point,
#: which alone knows the sources (see tests/core/test_layering.py).
board_tool: Optional[Callable[[], object]] = None
#: The board and schematic windows opened here (or by the entry point), kept alive by this
#: list until they are closed and have nothing left running.
_windows: List[QWidget] = []


def current() -> Optional["Hub"]:
    """The start screen, if it has been made."""
    return _hub


def show_hub() -> "Hub":
    """Show the start screen above other windows, making it the first time."""
    global _hub
    from kipi_si.gui.identity import tag_window
    from kipi_si.gui.single_instance import bring_to_front
    if _hub is None:
        _hub = Hub()
        tag_window(_hub)
    _hub.refresh()
    bring_to_front(_hub)
    return _hub


def _busy(win) -> bool:
    """Whether ``win`` (a board window) still has a background task running."""
    for name in ("_task", "_model_task"):
        task = getattr(win, name, None)
        try:
            if task is not None and task.isRunning():
                return True
        except RuntimeError:            # its C++ object is gone
            pass
    return False


def keep(win) -> None:
    """Keep ``win`` alive, and let go of the windows closed since that have finished."""
    def alive(w):
        try:
            return w.isVisible() or _busy(w)
        except RuntimeError:
            return False
    _windows[:] = [w for w in _windows if alive(w)]
    _windows.append(win)


def windows() -> List[QWidget]:
    """The board and schematic windows that are open."""
    out = []
    for w in _windows:
        try:
            if w.isVisible():
                out.append(w)
        except RuntimeError:
            pass
    return out


def busy() -> bool:
    """Whether any board window still has a background task running (see gui/app.py)."""
    return any(_busy(w) for w in _windows)


def open_board(path: Optional[str] = None, source=None):
    """A new board window: empty, as KiPI-SI on its own starts; reading the board file
    ``path`` once it shows; or showing ``source``'s board."""
    from kipi_si.gui.identity import tag_window
    from kipi_si.gui.main_window import MainWindow
    from kipi_si.gui.single_instance import bring_to_front
    win = MainWindow(source=source, tool=board_tool() if board_tool is not None else None)
    bring_to_front(win)     # shows it
    tag_window(win)
    keep(win)
    if path:
        win.when_ready(lambda: win.open_path(path))
    return win


def open_schematic(path: Optional[str] = None, parent: Optional[QWidget] = None, sch=None):
    """A new schematic window: ``sch`` (a :class:`~kipi_si.schematic.model.Schematic`,
    saved as ``path`` if given), else the schematic file ``path``, else empty; None (said in
    a message) if ``path`` cannot be read."""
    from kipi_si.gui.identity import tag_window
    from kipi_si.gui.single_instance import bring_to_front
    from kipi_si.schematic.gui import open_window
    try:
        win = open_window(path, sch)
    except (OSError, ValueError, KeyError, TypeError) as e:
        log.warning("Cannot open schematic %s: %s", path, e)
        QMessageBox.warning(parent, "KiPI-SI", f"Cannot open {path}:\n{e}")
        return None
    bring_to_front(win)
    tag_window(win)
    keep(win)
    return win


#: Each kind of file's colour: its badge, and its card's main button.
KIND_COLOR = {"schematic": "#3b82d6", "board": "#2e8b3e", "example": "#c08a2e"}
_EXAMPLES = Path(__file__).resolve().parents[2] / "examples"


def examples() -> List[Tuple[str, str, str, Callable[[QWidget], object]]]:
    """The examples to open in one click: (title, what it shows, kind, opener). The
    schematic is built in; the boards come with a source checkout (not the plugin)."""
    from kipi_si.schematic import model as M
    out = [("PCIe Gen 3 AC-coupled link", "Schematic · eye, COM, TDR", "schematic",
            lambda parent: open_schematic(parent=parent, sch=M.example()))]
    for rel, title, what in (
            ("si_demo/si_demo.kicad_pcb", "SI demo board", "KiCad board · PCIe, clocks"),
            ("multiphase_buck/multiphase_buck.kipi_si.json.gz", "Multiphase buck",
             "Board · DC IR drop, PDN")):
        path = _EXAMPLES / rel
        if path.is_file():
            out.append((title, what, "board", lambda parent, p=str(path): open_board(p)))
    return out


def file_kind(path: str, kind: str) -> str:
    """What the recent ``kind`` file ``path`` is: a board's format, or Schematic."""
    if kind == "schematic":
        return "Schematic"
    from kipi_si.sources.registry import format_for
    fmt = format_for(path)
    return fmt.name if fmt is not None else "Board"


def short_dir(path: str) -> str:
    """``path``'s folder, the home folder as ~."""
    folder, home = Path(path).parent, Path.home()
    try:
        return str(Path("~") / folder.relative_to(home))
    except ValueError:
        return str(folder)


def short_date(path: str) -> str:
    """When ``path`` was last changed: "29 Nov" this year, else "29 Nov 2025"."""
    t = _dt.datetime.fromtimestamp(Path(path).stat().st_mtime)
    return t.strftime("%d %b" if t.year == _dt.date.today().year else "%d %b %Y").lstrip("0")


class _Badge(QWidget):
    """A rounded square in ``kind``'s colour, faint on the window's, with ``icon`` in it.
    Painted from the palette each time, so it follows a theme switch."""

    def __init__(self, kind: str, icon: str, size: int, parent: QWidget):
        super().__init__(parent)
        self.kind, self.icon_name, self.side = kind, icon, size
        self.setFixedSize(size, size)

    def paintEvent(self, event):
        from kipi_si.gui import icons, theme
        col = QColor(KIND_COLOR[self.kind])
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(theme.mix(self.palette().color(QPalette.Window), col, 0.22))
        p.drawRoundedRect(self.rect(), self.side / 4, self.side / 4)
        side = self.side * 11 // 20
        off = (self.side - side) // 2
        icons.icon(self.icon_name, col.name()).paint(p, off, off, side, side)
        p.end()


def _dim(text: str, parent: QWidget, wrap: bool = False) -> QLabel:
    lab = QLabel(text, parent)
    lab.setStyleSheet("color: palette(placeholder-text);")
    lab.setWordWrap(wrap)
    return lab


def _bold(text: str, size: float, parent: QWidget) -> QLabel:
    lab = QLabel(text, parent)
    f = lab.font()
    f.setPointSizeF(f.pointSizeF() * size)
    f.setBold(True)
    lab.setFont(f)
    return lab


def _filled(text: str, kind: str, icon: str, parent: QWidget) -> QPushButton:
    """A card's main button, filled in ``kind``'s colour."""
    from kipi_si.gui import icons
    b = QPushButton(text, parent)
    b.setIcon(icons.icon(icon, "#ffffff"))        # white on any theme: not attached
    b.setMinimumHeight(34)
    col = QColor(KIND_COLOR[kind])
    b.setStyleSheet(
        f"QPushButton {{ color: white; font-weight: bold; padding: 7px 14px; "
        f"background: {col.name()}; border: none; border-radius: 6px; }}"
        f"QPushButton:hover {{ background: {col.lighter(115).name()}; }}"
        f"QPushButton:pressed {{ background: {col.darker(115).name()}; }}")
    return b


class _Card(QFrame):
    """A rounded panel."""

    def __init__(self, parent: QWidget, radius: int = 12):
        super().__init__(parent)
        self.setObjectName("card")
        self.setStyleSheet(f"QFrame#card {{ background: palette(base); "
                           f"border: 1px solid palette(mid); border-radius: {radius}px; }}")


class _ActionCard(_Card):
    """Schematic or Board: a badge, a title, what it does, and its buttons."""

    def __init__(self, kind: str, icon: str, title: str, text: str, parent: QWidget):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(20, 20, 20, 20)
        lay.setSpacing(16)
        lay.addWidget(_Badge(kind, icon, 48, self), 0, Qt.AlignTop)
        col = QVBoxLayout()
        col.setSpacing(6)
        col.addWidget(_bold(title, 1.45, self))
        col.addWidget(_dim(text, self, wrap=True))
        self.buttons = QHBoxLayout()
        self.buttons.setSpacing(10)
        col.addSpacing(6)
        col.addLayout(self.buttons)
        lay.addLayout(col, 1)

    def add(self, button: QPushButton):
        self.buttons.addWidget(button)


class RecentRow(QWidget):
    """One recent file: its badge, name, kind and folder, and when it changed last."""

    def __init__(self, path: str, kind: str, parent: QWidget):
        super().__init__(parent)
        self.path = path
        self.setToolTip(path)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)  # the list's item takes the click
        lay = QHBoxLayout(self)
        lay.setContentsMargins(10, 7, 12, 7)
        lay.setSpacing(12)
        lay.addWidget(_Badge(kind, "schematic" if kind == "schematic" else "board", 32, self))
        col = QVBoxLayout()
        col.setSpacing(1)
        name = Path(path).name
        for ext in (".kipi-sch.json", ".kipi_si.json.gz"):
            if name.endswith(ext):
                name = name[:-len(ext)]
        self.name = QLabel(name, self)
        f = self.name.font()
        f.setBold(True)
        self.name.setFont(f)
        col.addWidget(self.name)
        where = ElidedLabel(f"{file_kind(path, kind)}  ·  {short_dir(path)}", self)
        where.setStyleSheet("color: palette(placeholder-text);")
        where.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)   # the row fits the list
        col.addWidget(where)
        lay.addLayout(col, 1)
        lay.addWidget(_dim(short_date(path), self), 0, Qt.AlignTop)


class RecentList(QWidget):
    """A titled list of recent files with a Clear button."""

    def __init__(self, title: str, kind: str, empty: str, clear: Callable[[], None],
                 opener: Callable[[str], object], parent: QWidget):
        super().__init__(parent)
        self.kind, self.empty, self._clear, self._opener = kind, empty, clear, opener
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)
        head = QHBoxLayout()
        head.addWidget(_bold(title, 1.1, self))
        head.addStretch(1)
        self.btn_clear = QPushButton("Clear", self)
        self.btn_clear.setFlat(True)
        self.btn_clear.setToolTip(f"Empty the {title.lower()} list (the files stay)")
        self.btn_clear.setStyleSheet("QPushButton { color: palette(placeholder-text); "
                                     "border: none; padding: 2px 6px; }"
                                     "QPushButton:hover { color: palette(text); }")
        self.btn_clear.clicked.connect(self._cleared)
        head.addWidget(self.btn_clear)
        lay.addLayout(head)
        self.list = QListWidget(self)
        self.list.setObjectName("recent")
        self.list.setStyleSheet(
            "QListWidget#recent { background: palette(base); border: 1px solid palette(mid);"
            " border-radius: 10px; padding: 4px; outline: none; }"
            "QListWidget#recent::item { border-radius: 7px; }"
            "QListWidget#recent::item:hover, QListWidget#recent::item:selected {"
            " background: palette(alternate-base); }")
        self.list.setVerticalScrollMode(QListWidget.ScrollPerPixel)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)   # long folders elide
        self.list.itemClicked.connect(self._clicked)
        lay.addWidget(self.list, 1)

    def fill(self, paths: List[str]) -> None:
        self.list.clear()
        for p in paths:
            item = QListWidgetItem(self.list)
            item.setData(Qt.UserRole, p)
            item.setToolTip(p)
            row = RecentRow(p, self.kind, self.list)
            item.setSizeHint(row.sizeHint())
            self.list.setItemWidget(item, row)
        if not paths:
            item = QListWidgetItem(self.empty, self.list)
            item.setFlags(Qt.NoItemFlags)
            item.setTextAlignment(Qt.AlignCenter)
            item.setSizeHint(QSize(0, 60))
        self.btn_clear.setVisible(bool(paths))

    def paths(self) -> List[str]:
        return [self.list.item(i).data(Qt.UserRole) for i in range(self.list.count())
                if self.list.item(i).data(Qt.UserRole)]

    def _clicked(self, item: QListWidgetItem) -> None:
        path = item.data(Qt.UserRole)
        self.list.clearSelection()
        if path:
            self._opener(path)

    def _cleared(self) -> None:
        self._clear()
        self.fill([])


class _ExampleButton(QPushButton):
    """An example: its badge, its title and what it shows."""

    def __init__(self, title: str, what: str, kind: str, parent: QWidget):
        super().__init__(parent)
        self.setObjectName("example")
        self.setToolTip(f"Open the example {title}")
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet(
            "QPushButton#example { background: palette(base); border: 1px solid palette(mid);"
            " border-radius: 10px; text-align: left; }"
            "QPushButton#example:hover { background: palette(alternate-base); }")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(12)
        lay.addWidget(_Badge("example", "schematic" if kind == "schematic" else "board", 32,
                             self))
        col = QVBoxLayout()
        col.setSpacing(1)
        self.title = QLabel(title, self)
        f = self.title.font()
        f.setBold(True)
        self.title.setFont(f)
        col.addWidget(self.title)
        col.addWidget(_dim(what, self))
        lay.addLayout(col, 1)
        for lab in self.findChildren(QLabel):
            lab.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setMinimumHeight(lay.sizeHint().height())


class Hub(QWidget):
    """The start screen."""

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        from kipi_si.gui import about, icons, theme
        self.setWindowTitle("KiPI-SI")

        # ---- head: the name, and Help, About, dependencies, dark mode
        head = QHBoxLayout()
        head.setSpacing(12)
        icon = about.icon_path()
        if icon is not None:
            logo = QLabel(self)
            logo.setPixmap(QPixmap(str(icon)).scaled(44, 44, Qt.KeepAspectRatio,
                                                     Qt.SmoothTransformation))
            head.addWidget(logo)
        names = QVBoxLayout()
        names.setSpacing(0)
        names.addWidget(_bold("KiPI-SI", 1.6, self))
        names.addWidget(_dim(f"Power and signal integrity for PCBs · {__version__}", self))
        head.addLayout(names)
        head.addStretch(1)
        self.btn_help = QPushButton("Help", self)
        icons.attach(self.btn_help, "help")
        self.btn_help.setToolTip("Open the KiPI-SI user guide in your browser")
        self.btn_help.clicked.connect(self._help)
        head.addWidget(self.btn_help)
        self.btn_about = QPushButton("About", self)
        icons.attach(self.btn_about, "info")
        self.btn_about.setToolTip("Version, author and project links")
        self.btn_about.clicked.connect(lambda: about.AboutDialog(self).exec())
        head.addWidget(self.btn_about)
        self.btn_deps: Optional[QPushButton] = None
        if about.launcher_command() is not None:
            self.btn_deps = QPushButton("Dependencies…", self)
            self.btn_deps.setToolTip("Close KiPI-SI and open its setup, to add or remove "
                                     "PARDISO or reinstall KiPI-SI's packages; KiPI-SI starts "
                                     "again afterwards")
            self.btn_deps.clicked.connect(self._manage_dependencies)
            head.addWidget(self.btn_deps)
        self.act_dark = theme.dark_mode_action(self)
        self.btn_dark = QToolButton(self)
        self.btn_dark.setDefaultAction(self.act_dark)
        self.btn_dark.setToolButtonStyle(Qt.ToolButtonIconOnly)
        head.addWidget(self.btn_dark)

        # ---- the two cards
        self.card_schematic = _ActionCard(
            "schematic", "schematic", "Schematic",
            "Draw a channel from drivers, lines, vias and receivers, then lay it out and "
            "simulate it.", self)
        self.btn_schematic = _filled("New schematic", "schematic", "plus", self)
        self.btn_schematic.setToolTip("An empty schematic in a new window")
        self.btn_schematic.clicked.connect(lambda: open_schematic(parent=self))
        self.card_schematic.add(self.btn_schematic)
        self.btn_open_schematic = QPushButton("Open…", self)
        self.btn_open_schematic.setMinimumHeight(34)
        icons.attach(self.btn_open_schematic, "open")
        self.btn_open_schematic.setToolTip("Open a schematic file")
        self.btn_open_schematic.clicked.connect(self._open_schematic_file)
        self.card_schematic.add(self.btn_open_schematic)
        self.card_schematic.buttons.addStretch(1)

        self.card_board = _ActionCard(
            "board", "board", "Board",
            "KiCad, Altium, ODB++, HyperLynx or a saved snapshot: DC, AC, noise and signal "
            "integrity.", self)
        self.btn_board = _filled("Open board…", "board", "board", self)
        self.btn_board.setToolTip("Open a board file in a new window")
        self.btn_board.clicked.connect(self._open_board_file)
        self.card_board.add(self.btn_board)
        self.card_board.buttons.addStretch(1)

        # ---- recent files
        from kipi_si.gui import recent
        self.recent_schematics = RecentList(
            "Recent schematics", "schematic", "No recent schematics",
            recent.clear_schematics, lambda p: open_schematic(p, parent=self), self)
        self.recent_boards = RecentList("Recent boards", "board", "No recent boards",
                                        recent.clear, open_board, self)
        # The lists themselves (the tests, and older callers, look in them).
        self.list_schematics = self.recent_schematics.list
        self.list_boards = self.recent_boards.list

        grid = QGridLayout()
        grid.setHorizontalSpacing(20)
        grid.setVerticalSpacing(24)
        grid.addWidget(self.card_schematic, 0, 0)
        grid.addWidget(self.card_board, 0, 1)
        grid.addWidget(self.recent_schematics, 1, 0)
        grid.addWidget(self.recent_boards, 1, 1)
        grid.setRowStretch(1, 1)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)

        # ---- examples
        ex_head = QHBoxLayout()
        ex_head.addWidget(_bold("Examples", 1.1, self))
        ex_head.addSpacing(8)
        ex_head.addWidget(_dim("open one to see what KiPI-SI does", self))
        ex_head.addStretch(1)
        ex_row = QHBoxLayout()
        ex_row.setSpacing(14)
        self.example_buttons: List[QPushButton] = []
        for title, what, kind, opener in examples():
            b = _ExampleButton(title, what, kind, self)
            b.clicked.connect(lambda _c=False, o=opener: o(self))
            ex_row.addWidget(b, 1)
            self.example_buttons.append(b)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 22, 28, 24)
        lay.setSpacing(22)
        lay.addLayout(head)
        lay.addLayout(grid, 1)
        lay.addSpacing(-6)
        lay.addLayout(ex_head)
        lay.addSpacing(-12)
        lay.addLayout(ex_row)
        self.resize(960, 680)
        self.refresh()

    # ------------------------------------------------------------ opening
    def _open_schematic_file(self):
        from kipi_si.schematic.gui import ask_schematic
        path = ask_schematic(self)
        if path:
            open_schematic(path, parent=self)

    def _open_board_file(self):
        from qtpy.QtWidgets import QFileDialog
        from kipi_si.sources.registry import file_filter
        path, _ = QFileDialog.getOpenFileName(self, "Open board", "", file_filter())
        if path:
            open_board(path)

    # ------------------------------------------------------------ recent files
    def refresh(self) -> None:
        """List the recent files again (another window may have opened or saved one)."""
        from kipi_si.gui import recent
        self.recent_schematics.fill(recent.schematics())
        self.recent_boards.fill(recent.boards())

    def changeEvent(self, event):
        if event.type() == QEvent.ActivationChange and self.isActiveWindow():
            self.refresh()
        super().changeEvent(event)

    # ------------------------------------------------------------ footer
    def _help(self):
        from kipi_si.gui.help import open_help
        open_help(self)

    def _manage_dependencies(self):
        from kipi_si.gui.about import start_setup
        if start_setup(self):
            QApplication.instance().closeAllWindows()

    # ------------------------------------------------------------ close
    def closeEvent(self, event):
        """With other windows open, only hide: KiPI-SI quits when its last window closes."""
        if windows():
            event.ignore()
            self.hide()
            return
        super().closeEvent(event)
