"""The start screen: Schematic and Board cards, recent files, examples, and staying open
as a hub."""

import os
import shutil
import sys
from pathlib import Path

import pytest

pytest.importorskip("qtpy")
pytest.importorskip("pyvistaqt")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from qtpy.QtCore import Qt  # noqa: E402
from qtpy.QtWidgets import QApplication, QLabel, QToolBar  # noqa: E402

from faradeye.gui import hub, recent  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def fresh(monkeypatch, tmp_path):
    """No start screen nor windows from another test; recent files kept in ``tmp_path``."""
    from qtpy.QtCore import QSettings
    ini = str(tmp_path / "settings.ini")
    monkeypatch.setattr(recent, "settings", lambda: QSettings(ini, QSettings.IniFormat))
    monkeypatch.setattr(hub, "_hub", None)
    monkeypatch.setattr(hub, "_windows", [])
    yield
    for w in list(hub._windows):
        w.close()
    if hub._hub is not None:
        hub._hub.deleteLater()


def _schematic(tmp_path) -> Path:
    from faradeye.schematic import model as M
    path = tmp_path / f"link{M.EXTENSION}"
    M.example().save(str(path))
    return path


def test_start_screen_offers_schematic_and_board(app):
    h = hub.show_hub()
    assert hub.current() is h and h.isVisible()
    assert h.btn_schematic.text() == "New schematic" and h.btn_board.text() == "Open board…"
    assert h.list_schematics.item(0).text() == "No recent schematics"
    assert h.list_boards.item(0).text() == "No recent boards"
    assert not h.recent_schematics.btn_clear.isVisibleTo(h)     # nothing to clear
    assert hub.show_hub() is h                     # made once


def test_schematic_button_opens_a_new_window_each_time(app):
    from faradeye.schematic.gui import SchematicWindow
    h = hub.show_hub()
    h.btn_schematic.click()
    h.btn_schematic.click()
    opened = hub.windows()
    assert len(opened) == 2 and all(isinstance(w, SchematicWindow) for w in opened)
    assert h.isVisible()                           # the hub stays


def test_open_board_asks_for_a_file_and_opens_it(app, monkeypatch):
    from qtpy.QtWidgets import QFileDialog
    h = hub.show_hub()
    opened = []
    monkeypatch.setattr(hub, "open_board", lambda p=None, source=None: opened.append(p))
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a, **k: ("", ""))
    h.btn_board.click()
    assert opened == []                            # cancelled: nothing opens
    monkeypatch.setattr(QFileDialog, "getOpenFileName", lambda *a, **k: ("/b.kicad_pcb", ""))
    h.btn_board.click()
    assert opened == ["/b.kicad_pcb"]


def test_open_schematic_asks_for_a_file_and_opens_it(app, tmp_path, monkeypatch):
    from faradeye.schematic import gui as sgui
    path = _schematic(tmp_path)
    monkeypatch.setattr(sgui, "ask_schematic", lambda parent=None: str(path))
    h = hub.show_hub()
    h.btn_open_schematic.click()
    assert [w.path for w in hub.windows()] == [str(path)]


def test_closing_the_hub_with_windows_open_only_hides_it(app):
    h = hub.show_hub()
    h.btn_schematic.click()
    h.close()
    assert not h.isVisible() and hub.current() is h
    for w in hub.windows():
        w.close()
    assert hub.show_hub() is h and h.isVisible()   # comes back on request
    assert h.close()                               # nothing else open: it really closes


def test_recent_schematics_are_listed_and_open_in_one_click(app, tmp_path):
    path = _schematic(tmp_path)
    win = hub.open_schematic(str(path))
    assert win is not None and win.path == str(path)
    assert recent.schematics() == [str(path.resolve())]
    h = hub.show_hub()
    item = h.list_schematics.item(0)
    assert item.data(Qt.UserRole) == str(path.resolve())
    row = h.list_schematics.itemWidget(item)
    assert row.name.text() == "link" and "Schematic" in row.findChildren(QLabel)[-2].text()
    h.recent_schematics._clicked(item)
    assert len(hub.windows()) == 2


def test_clear_empties_a_recent_list(app, tmp_path):
    path = _schematic(tmp_path)
    recent.add_schematic(path)
    h = hub.show_hub()
    assert h.recent_schematics.paths() == [str(path.resolve())]
    h.recent_schematics.btn_clear.click()
    assert recent.schematics() == [] and h.recent_schematics.paths() == []
    assert path.is_file()                          # the file itself stays


def test_recent_rows_name_the_board_format_and_folder():
    assert hub.file_kind("/a/b.PcbDoc", "board") == "Altium Designer"
    assert hub.file_kind("/a/b.hyp", "board") == "HyperLynx"
    assert hub.file_kind("/a/b.faradeye-sch.json", "schematic") == "Schematic"
    assert hub.short_dir(str(Path.home() / "x" / "y.hyp")) == str(Path("~") / "x")


def test_the_schematic_example_opens_in_one_click(app):
    from faradeye.schematic.gui import SchematicWindow
    h = hub.show_hub()
    first = h.example_buttons[0]
    assert first.title.text() == "PCIe Gen 3 AC-coupled link"
    first.click()
    (win,) = hub.windows()
    assert isinstance(win, SchematicWindow) and win.sch.channels and win.path is None


def test_saving_a_schematic_lists_it(app, tmp_path):
    path = tmp_path / "saved.faradeye-sch.json"
    win = hub.open_schematic()
    win.path = str(path)
    assert win.save()
    assert recent.schematics() == [str(path.resolve())]


def test_a_schematic_that_cannot_be_read_is_said_and_opens_nothing(app, tmp_path, monkeypatch):
    from qtpy.QtWidgets import QMessageBox
    said = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *a, **k: said.append(a[2]))
    bad = tmp_path / "bad.faradeye-sch.json"
    bad.write_text("not json")
    assert hub.open_schematic(str(bad)) is None
    assert said and "bad.faradeye-sch.json" in said[0] and hub.windows() == []


def test_recent_board_opens_in_a_new_window(app, no_3d, tmp_path, monkeypatch):
    import time
    from faradeye.gui.main_window import MainWindow
    data = Path(__file__).parents[1] / "data" / "kicad_pcb"
    for name in ("features.kicad_pcb", "features.kicad_pro"):
        shutil.copy(data / name, tmp_path / name)
    board = tmp_path / "features.kicad_pcb"
    recent.add(board)
    h = hub.show_hub()
    row = h.list_boards.itemWidget(h.list_boards.item(0))
    assert row.name.text() == "features.kicad_pcb"
    opened = []
    monkeypatch.setattr(MainWindow, "open_path", lambda self, p: opened.append(p))
    h.recent_boards._clicked(h.list_boards.item(0))
    t0 = time.time()
    while not opened and time.time() - t0 < 5:     # once the window's view is built
        app.processEvents()
        time.sleep(0.01)
    assert opened == [str(board.resolve())]
    assert len(hub.windows()) == 1


def test_start_screen_button_in_both_windows(app, no_3d):
    from faradeye.gui.main_window import MainWindow
    w = MainWindow()
    names = [a.text() for a in w.findChild(QToolBar).actions()]
    assert "Start screen" in names
    w.act_hub.trigger()
    assert hub.current() is not None and hub.current().isVisible()
    w.close()
    s = hub.open_schematic()
    file_menu = s.menuBar().actions()[0].menu()
    assert "Start screen" in [a.text() for a in file_menu.actions()]


def test_the_plugin_has_no_start_screen_button(app, no_3d, plugin_host):
    from faradeye.gui.main_window import MainWindow
    w = MainWindow()
    assert "Start screen" not in [a.text() for a in w.findChild(QToolBar).actions()]
    w.close()


def test_manage_dependencies_only_when_the_launcher_started_faradeye(app, monkeypatch):
    from faradeye.gui import about
    monkeypatch.setattr(about, "launcher_command", lambda: None)
    assert hub.Hub().btn_deps is None
    monkeypatch.setattr(about, "launcher_command", lambda: [sys.executable, "launcher.py"])
    assert hub.Hub().btn_deps is not None


def test_a_schematic_file_on_the_command_line_skips_the_start_screen(app, tmp_path,
                                                                      monkeypatch):
    from faradeye import __main__ as entry
    from faradeye.gui import app as gui_app
    got = {}
    monkeypatch.setattr(gui_app, "run_standalone", lambda **k: got.update(k) or 0)
    monkeypatch.setattr(entry, "missing_packages", lambda: [])
    monkeypatch.setattr(gui_app, "setup_logging", lambda *a, **k: None)

    class Guard:
        def release(self):
            pass
    from faradeye.gui import single_instance
    monkeypatch.setattr(single_instance, "claim", lambda: Guard())
    path = _schematic(tmp_path)
    assert entry.main([str(path)]) == 0
    assert got["schematic"] == str(path.resolve()) and got["source"] is None
    assert entry.main([]) == 0
    assert got["schematic"] is None and got["source"] is None
