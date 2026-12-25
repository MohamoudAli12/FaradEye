"""Where KiCad keeps its settings and the user's files, one folder per KiCad version."""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from typing import List

#: The Flatpak KiCad's own home, on Linux.
FLATPAK = Path.home() / ".var" / "app" / "org.kicad.KiCad"


def config_roots() -> List[Path]:
    """KiCad's settings folders (``kicad/`` holding a folder per version), most likely
    first. ``KICAD_CONFIG_HOME`` is KiCad's own override."""
    roots: List[Path] = []
    env = os.environ.get("KICAD_CONFIG_HOME")
    if env:
        roots.append(Path(env))
    home = Path.home()
    if sys.platform == "win32":
        if os.environ.get("APPDATA"):
            roots.append(Path(os.environ["APPDATA"]) / "kicad")
    elif sys.platform == "darwin":
        roots.append(home / "Library" / "Preferences" / "kicad")
    else:
        xdg = os.environ.get("XDG_CONFIG_HOME")
        roots.append((Path(xdg) if xdg else home / ".config") / "kicad")
        roots.append(FLATPAK / "config" / "kicad")
    return roots


def version_key(name: str):
    try:
        return tuple(int(p) for p in name.split("."))
    except ValueError:
        return (-1,)


def settings_dirs(kicad_version: str = "") -> List[Path]:
    """Existing per-version settings folders with a ``pcbnew.json``: the running KiCad's
    version first, then the newest."""
    m = re.match(r"\D*(\d+)\.(\d+)", kicad_version or "")
    wanted = [f"{m.group(1)}.{m.group(2)}", f"{m.group(1)}.0"] if m else []
    found = []
    for rank, root in enumerate(config_roots()):
        try:
            found += [(rank, d) for d in root.iterdir() if (d / "pcbnew.json").is_file()]
        except OSError:
            continue

    def order(item):
        rank, d = item
        mine = wanted.index(d.name) if d.name in wanted else len(wanted)
        return (mine, tuple(-x for x in version_key(d.name)), rank)

    return [d for _, d in sorted(found, key=order)]


def _documents() -> Path:
    """The user's Documents folder on Windows, wherever it was moved to (OneDrive)."""
    if sys.platform == "win32":
        import ctypes
        buf = ctypes.create_unicode_buffer(260)
        if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf) == 0:  # CSIDL_PERSONAL
            return Path(buf.value)
    return Path.home() / "Documents"


def user_dir(version: str) -> Path:
    """KiCad ``version``'s ("10.0") own folder for the user's files, which holds ``plugins``
    and ``3rdparty``. ``KICAD_DOCUMENTS_HOME`` is KiCad's own override."""
    windows_or_mac = sys.platform in ("win32", "darwin")
    env = os.environ.get("KICAD_DOCUMENTS_HOME")
    xdg = os.environ.get("XDG_DATA_HOME")
    if env:
        base = Path(env)
    elif windows_or_mac:
        base = _documents()
    else:
        base = Path(xdg) if xdg else Path.home() / ".local" / "share"
    return base / ("KiCad" if windows_or_mac else "kicad") / version


def third_party_dirs(version: str) -> List[Path]:
    """The Plugin and Content Manager's folders for KiCad ``version`` ("10.0"), where it
    installs plugins, and themes under ``colors/``: ``KICAD<major>_3RD_PARTY`` when set,
    else the platform's place, the Flatpak's too."""
    out: List[Path] = []
    env = os.environ.get(f"KICAD{version.split('.')[0]}_3RD_PARTY")
    if env:
        out.append(Path(env))
    out.append(user_dir(version) / "3rdparty")
    if sys.platform not in ("win32", "darwin"):
        out.append(FLATPAK / "data" / "kicad" / version / "3rdparty")
    return out
