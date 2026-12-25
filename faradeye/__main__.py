"""Command-line entry point.

    python -m faradeye                      # standalone: the start screen (Schematic or Board)
    python -m faradeye board.faradeye.json.gz   # standalone, opening this board file
    python -m faradeye link.faradeye-sch.json   # standalone, opening this schematic
    python -m faradeye --dump out.json.gz   # extract from the running KiCad and save, no GUI
    python -m faradeye --create-shortcut    # put FaradEye in the Start menu / applications menu
    python -m faradeye --install-kicad-plugin   # add the FaradEye button to KiCad

Started from a terminal, FaradEye runs standalone and needs no KiCad. Installed as a package
(pip, pipx, uv tool), its first start puts it in the Start menu or applications menu. To run the plugin
workflow from a terminal instead (connect to the running KiCad PCB editor), set
``FARADEYE_HOST=plugin``; ``--snapshot`` then opens a saved snapshot beside it.
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="faradeye", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("board", nargs="?", help="board file to open")
    ap.add_argument("--snapshot", help="open a saved board snapshot (same as BOARD)")
    ap.add_argument("--schematic", action="store_true",
                    help="standalone, with no file: a new schematic, not the start screen")
    ap.add_argument("--dump", metavar="PATH", help="extract from KiCad, save snapshot, exit")
    ap.add_argument("--refill", action="store_true", help="refill zones before extracting")
    ap.add_argument("--create-shortcut", action="store_true",
                    help="put FaradEye in the Start menu (Windows), the applications menu (Linux) "
                         "or ~/Applications (macOS), then exit")
    ap.add_argument("--install-kicad-plugin", action="store_true",
                    help="add the FaradEye button to KiCad's PCB editor, run by this "
                         "installed FaradEye, then exit")
    ap.add_argument("--remove-kicad-plugin", action="store_true",
                    help="take away the button --install-kicad-plugin added, then exit")
    ap.add_argument("--debug", action="store_true")
    args = ap.parse_args(argv)
    if args.create_shortcut:
        from faradeye.launcher.shortcut import ShortcutError, create
        try:
            print(f"FaradEye is in your applications now ({create()}).")
            return 0
        except ShortcutError as e:
            print(f"No shortcut was made: {e}", file=sys.stderr)
            return 2
    path = args.board or args.snapshot
    missing = missing_packages()
    if missing:
        print(f"This Python ({sys.executable}) does not have FaradEye's packages "
              f"({', '.join(missing)} are missing).\n\nStart FaradEye with faradeye_launcher.py "
              "instead: it installs them into an environment of its own the first time.\n"
              f"    python \"{Path(__file__).resolve().parents[1] / 'faradeye_launcher.py'}\"",
              file=sys.stderr)
        return 2
    if args.install_kicad_plugin or args.remove_kicad_plugin:
        from faradeye.sources.kicad_ipc import plugin_install
        return plugin_install.run(remove=args.remove_kicad_plugin)

    from faradeye.gui.app import setup_logging
    setup_logging(logging.DEBUG if args.debug else logging.INFO)

    if args.dump:
        from faradeye.sources.kicad_ipc.extract import connect, extract_board
        from faradeye.core.model.snapshot_io import save
        from faradeye.core.progress import ProgressReporter
        prog = ProgressReporter()
        kicad, board = connect(progress=prog)
        snap = extract_board(board, refill_zones=args.refill, progress=prog)
        snap.kicad_version = str(kicad.get_version())
        save(snap, args.dump)
        print(f"Saved {args.dump}")
        return 0

    from faradeye.host import Host, detect, set_current
    host = detect()
    set_current(host)
    if host is Host.STANDALONE:
        from faradeye.launcher.shortcut import create_once
        made = create_once()
        if made:
            print(f"FaradEye is in your applications now ({made}).")
    source = schematic = None
    if host is Host.STANDALONE and path:
        if _is_schematic(path):
            if not Path(path).is_file():
                print(f"No such file: {path}", file=sys.stderr)
                return 2
            schematic = str(Path(path).resolve())
        else:
            source = _open(path)
            if source is None:
                return 2

    from faradeye.gui import single_instance
    instance = single_instance.claim()
    if instance is None:
        print("FaradEye is already running", file=sys.stderr)
        return 0
    try:
        if host is Host.STANDALONE:
            from faradeye.gui.app import run_standalone
            from faradeye.sources.kicad_ipc.source import KiCadPartModels
            return run_standalone(source=source, schematic=schematic, instance=instance,
                                  board_tool=KiCadPartModels, new_schematic=args.schematic)
        if path:
            from faradeye.gui.app import run
            from faradeye.core.model.snapshot_io import load
            from faradeye.sources.kicad_ipc.source import InstalledKiCad, KiCadLiveSource
            # Load from KiCad still works: it connects on first use.
            source = KiCadLiveSource()
            return run(source=source, tool=InstalledKiCad(source),
                       snapshot=load(path), instance=instance)
        return _run_live(instance)
    finally:
        instance.release()


# The modules of requirements-standalone.txt, by the name they are imported under.
_MODULES = ("qtpy", "PySide6", "pyvista", "pyvistaqt", "numpy", "shapely", "scipy",
            "triangle", "pyamg", "plotly", "matplotlib", "yaml", "sparta")


def missing_packages():
    """FaradEye's packages this Python cannot import, without importing any of them."""
    import importlib.util
    return [m for m in _MODULES if importlib.util.find_spec(m) is None]


#: A schematic file's name ends so (faradeye.schematic.model.EXTENSION, not imported here so
#: that a bare start reads no more than it needs before its window shows).
SCHEMATIC_EXTENSION = ".faradeye-sch.json"


def _is_schematic(path) -> bool:
    return str(path).lower().endswith(SCHEMATIC_EXTENSION)


def _open(path):
    """The source for the board file ``path``, or None (said on stderr) if FaradEye cannot
    read it."""
    from faradeye.sources import registry
    if not Path(path).exists():
        print(f"No such file: {path}", file=sys.stderr)
        return None
    try:
        boards = registry.boards_in(path)
        if len(boards) > 1:
            print(f"{Path(path).name} has {len(boards)} boards; opening {boards[0].name} "
                  f"(open the .PcbDoc itself for another)", file=sys.stderr)
        return registry.open_board(path)
    except ValueError as e:
        print(e, file=sys.stderr)
        return None


def _run_live(instance) -> int:
    from faradeye.gui.app import run
    from faradeye.sources.kicad_ipc.extract import ExtractionError, connect
    from faradeye.sources.kicad_ipc.source import InstalledKiCad, KiCadLiveSource
    from faradeye.core.progress import ProgressReporter
    try:
        kicad, board = connect(progress=ProgressReporter())
    except ExtractionError as e:
        print(e, file=sys.stderr)
        return 1
    source = KiCadLiveSource(kicad, board)
    return run(source=source, tool=InstalledKiCad(source), instance=instance)


if __name__ == "__main__":
    # Windows, started windowed (the launcher): on to FaradEye.exe, so Task Manager shows FaradEye
    # rather than Python (#124).
    from faradeye.launcher.named_exe import relaunch
    code = relaunch(["-m", "faradeye", *sys.argv[1:]])
    sys.exit(main() if code is None else code)
