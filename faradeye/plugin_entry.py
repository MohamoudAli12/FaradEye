"""FaradEye as KiCad's plugin: what the toolbar button runs.

``faradeye_entry.py`` calls it in the plugin KiCad installed, with an environment of its own;
the small plugin of ``faradeye --install-kicad-plugin`` runs ``python -m faradeye.plugin_entry``
on the Python FaradEye was installed in (:mod:`faradeye.sources.kicad_ipc.plugin_install`).
KiCad sets KICAD_API_SOCKET / KICAD_API_TOKEN, so kipy connects to the instance that
launched us.
"""

from __future__ import annotations

import os
import re
import sys
from typing import Sequence

_PYTHON_DIR = re.compile(r"python(\d+)\.(\d+)")


def foreign_python_path(path: str, version=sys.version_info) -> bool:
    """Whether ``path`` belongs to a Python other than this one (a ``pythonX.Y`` folder in it,
    such as /usr/lib/python3.14/site-packages).

    KiCad starts a plugin with its own PYTHONPATH, whatever interpreter the plugin is set to
    use. Arch's KiCad runs on the system Python 3.14 and so hands over
    /usr/lib/python3.14/site-packages; the plugin's venv runs on 3.13 (no 3.14 wheels for
    triangle), and the 3.14 builds there (PySide6, numpy) load ahead of the venv's and fail:
    "No module named 'shiboken6.Shiboken'", and the button does nothing. A sitecustomize.py
    put by hand into KiCad's venv once did this; KiCad rebuilds that venv, so it lives here.
    """
    for part in path.replace("\\", "/").lower().split("/"):
        m = _PYTHON_DIR.fullmatch(part)
        if m and (int(m[1]), int(m[2])) != tuple(version[:2]):
            return True
    return False


def drop_foreign_python_paths() -> None:
    """Take other Pythons' folders off sys.path, and out of PYTHONPATH for the processes
    FaradEye starts (pip for PARDISO, the help browser)."""
    sys.path[:] = [p for p in sys.path if not foreign_python_path(p)]
    if os.environ.get("PYTHONPATH"):
        kept = [p for p in os.environ["PYTHONPATH"].split(os.pathsep)
                if p and not foreign_python_path(p)]
        if kept:
            os.environ["PYTHONPATH"] = os.pathsep.join(kept)
        else:
            del os.environ["PYTHONPATH"]


def main(start: Sequence[str] = ("-m", "faradeye.plugin_entry")) -> int:
    """Run the plugin. ``start`` is what Python was given to get here."""
    drop_foreign_python_paths()             # before anything imports Qt or numpy
    # Windows: on to FaradEye.exe, so Task Manager shows FaradEye rather than Python (#124).
    from faradeye.launcher.named_exe import relaunch
    code = relaunch([*start, *sys.argv[1:]])
    if code is not None:
        return code
    from faradeye.gui import app as faradeye_app
    from faradeye.gui.app import run, setup_logging

    setup_logging(console=False)
    # KiCad captures plugin stdout/stderr through a pipe it does not always drain; a full
    # pipe blocks the writer forever. Send everything to this session's log folder.
    faradeye_app.detach_std_streams()
    os.environ.setdefault("QT_API", "pyside6")
    from faradeye.host import Host, set_current
    set_current(Host.PLUGIN)
    from faradeye.gui import single_instance
    instance = single_instance.claim()
    if instance is None:        # another FaradEye is open; it was brought to the front
        return 0
    try:
        def connect_kicad():
            # Before anything loads MKL: finish a PARDISO removal asked for last time (#129).
            from faradeye.gui import pardiso_setup
            pardiso_setup.startup()
            from faradeye.core.progress import ProgressReporter
            from faradeye.sources.kicad_ipc.extract import connect
            from faradeye.sources.kicad_ipc.source import InstalledKiCad, KiCadLiveSource
            kicad, board = connect(progress=ProgressReporter())
            source = KiCadLiveSource(kicad, board)
            return source, InstalledKiCad(source)

        # The window first, so the click in KiCad is answered at once (#55); FaradEye connects
        # to KiCad once it is showing.
        return run(instance=instance, connect=connect_kicad)
    finally:
        instance.release()


if __name__ == "__main__":
    sys.exit(main())
