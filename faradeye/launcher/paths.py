"""Where the launcher keeps FaradEye's environment, and where FaradEye itself is.

The environment is per user, outside the FaradEye folder, so the folder can be read-only,
shared or replaced by a newer FaradEye without losing it:

* Windows: ``%LOCALAPPDATA%\\FaradEye``
* macOS: ``~/Library/Application Support/FaradEye``
* Linux: ``$XDG_DATA_HOME/faradeye`` (``~/.local/share/faradeye``)

``FARADEYE_HOME`` puts it somewhere else.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Mapping, Optional

HOME_ENV = "FARADEYE_HOME"

#: The FaradEye folder: the one holding the ``faradeye`` package, ``requirements*.txt`` and docs.
FARADEYE_ROOT = Path(__file__).resolve().parents[2]

#: FaradEye's icons and logos. Inside the package, so a pip install has them too.
RESOURCES = Path(__file__).resolve().parents[1] / "resources"


def data_dir(environ: Optional[Mapping[str, str]] = None, platform: Optional[str] = None,
             home: Optional[Path] = None) -> Path:
    """The folder the launcher keeps everything in."""
    env = os.environ if environ is None else environ
    platform = platform or sys.platform
    home = home or Path.home()
    if env.get(HOME_ENV):
        return Path(env[HOME_ENV])
    if platform == "win32":
        base = env.get("LOCALAPPDATA")
        return Path(base) / "FaradEye" if base else home / "AppData" / "Local" / "FaradEye"
    if platform == "darwin":
        return home / "Library" / "Application Support" / "FaradEye"
    xdg = env.get("XDG_DATA_HOME")
    return (Path(xdg) if xdg else home / ".local" / "share") / "faradeye"


def env_dir(data: Optional[Path] = None) -> Path:
    """FaradEye's virtual environment."""
    return (data or data_dir()) / "venv"


def env_python(env: Path, windowed: bool = False, platform: Optional[str] = None) -> Path:
    """The environment's Python; ``windowed`` is the one with no console (Windows)."""
    if (platform or sys.platform) == "win32":
        return env / "Scripts" / ("pythonw.exe" if windowed else "python.exe")
    return env / "bin" / "python"


def state_path(env: Path) -> Path:
    """What the launcher installed into ``env`` (see :mod:`faradeye.launcher.state`)."""
    return env / "faradeye-setup.json"


def log_dir(data: Optional[Path] = None) -> Path:
    return (data or data_dir()) / "logs"


def requirements_file(root: Path = FARADEYE_ROOT) -> Path:
    """What FaradEye needs standalone (pyproject.toml's dependencies)."""
    return root / "requirements-standalone.txt"
