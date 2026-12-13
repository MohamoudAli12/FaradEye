"""The board window's panels fold away, so the view can fill the window: the Board panel
and the setup to a rail, the log to one line, all three at once with Focus."""

import os

import pytest

pytest.importorskip("qtpy")
pytest.importorskip("pyvistaqt")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from qtpy.QtWidgets import QApplication, QDockWidget, QScrollArea  # noqa: E402

from faradeye.gui.cards import FoldedBar, Rail  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


@pytest.fixture
def window(app, no_3d):
    from faradeye.gui.main_window import MainWindow
    w = MainWindow()
    w.resize(1500, 900)
    w.show()
    QApplication.processEvents()
    yield w
    w.close()


def _pump():
    for _ in range(5):
        QApplication.processEvents()


def test_the_board_panel_folds_to_a_rail_and_opens_back(window):
    dock = window.findChild(QDockWidget, "board_dock")
    area = dock.widget()
    window.board_fold.fold(True)
    _pump()
    assert isinstance(dock.titleBarWidget(), Rail)
    assert dock.width() == Rail.WIDTH
    assert not area.isVisible()
    window.board_fold.fold(False)
    _pump()
    assert dock.widget() is area and area.isVisible()
    assert dock.titleBarWidget() is window.board_fold.header
    assert dock.width() >= 300


def test_the_folded_log_is_one_line_as_wide_as_before(window):
    dock = window.log_dock
    _pump()
    wide = dock.width()
    window.log("== Solving DC\nSolved DC in 1.2 s")
    window.log_fold.fold(True)
    _pump()
    bar = dock.titleBarWidget()
    assert isinstance(bar, FoldedBar)
    assert dock.height() <= 44
    assert dock.width() == wide         # not shrunk to its title's width
    assert bar.message.text() == "Solved DC in 1.2 s"


def test_the_folded_log_keeps_showing_the_progress(window):
    window.log_fold.fold(True)
    window.progress_bar.setRange(0, 1000)
    window.progress_bar.setValue(400)
    assert window.progress_bar.mirror.value() == 400
    window.progress_bar.setRange(0, 0)
    assert window.progress_bar.mirror.maximum() == 0


def test_focus_folds_every_panel_and_restore_opens_them(window):
    window.toggle_focus()
    assert all(f.folded for f in window._folds)
    assert window.btn_focus.text() == "Restore"
    window.toggle_focus()
    assert not any(f.folded for f in window._folds)
    assert window.btn_focus.text() == "Focus"


def test_focus_folds_the_rest_when_some_are_folded(window):
    window.log_fold.fold(True)
    window.toggle_focus()
    assert all(f.folded for f in window._folds)


def test_a_rail_badge_opens_the_board_panel(window):
    window.board_fold.fold(True)
    rail = window.board_fold.folded_widget
    assert len(rail.badges) == 4         # Nets, Copper layers, Display, Info
    rail.badges[3].parent().click()
    assert not window.board_fold.folded


def test_showing_the_log_opens_it(window):
    window.log_fold.fold(True)
    window._show_log()
    assert not window.log_fold.folded


def test_folded_panels_stay_folded_in_the_next_window(app, no_3d, window):
    window.board_fold.fold(True)
    window.solve_fold.fold(True)
    from faradeye.gui.main_window import MainWindow
    other = MainWindow()
    try:
        assert other.board_fold.folded and other.solve_fold.folded
        assert not other.log_fold.folded
    finally:
        other.close()


def test_the_setup_header_follows_the_mode(window):
    header = window.solve_fold.header
    assert header.title.text() == "PI setup" and header.badge.icon_name == "bolt"
    window.set_mode("si")
    assert header.title.text() == "Signal Integrity setup"
    assert header.badge.icon_name == "wave"
    assert "Quick Scan" in header.subtitle.text()
    assert window.solve_fold.folded_widget.badges[0].icon_name == "wave"


def test_the_board_dock_still_holds_its_scroll_area(window):
    assert isinstance(window.findChild(QDockWidget, "board_dock").widget(), QScrollArea)
