"""Copper layer colors from the PCB editor's color theme.

KiCad's API does not expose the color theme, so it is read from KiCad's settings folder:
``pcbnew.json`` names the theme (``appearance.color_theme``) and ``colors/<theme>.json``
holds its colors. Anything missing (no settings folder, a built-in theme, a layer the theme
leaves out, a file that does not parse) falls back to KiCad's built-in default theme, so the
colors are always KiCad's even when the user's theme cannot be read.
"""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Dict, Optional, Tuple

from faradeye.core.viz.layer_colors import DEFAULT_COPPER, RGB
from faradeye.sources.kicad_ipc import folders

log = logging.getLogger(__name__)

_BUILTIN = ("", "_builtin_default", "_builtin_classic")
_COLOR = re.compile(r"rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)")


def parse_color(text) -> Optional[RGB]:
    m = _COLOR.match(str(text).strip())
    if m is None:
        return None
    return tuple(min(255, max(0, int(round(float(v))))) for v in m.groups())


def _named(files, name: str, stem: str) -> Optional[Path]:
    """The first of ``files`` named ``stem``.json, else whose display name is ``name``."""
    files = list(files)
    for f in files:
        if f.name.lower() == f"{stem.lower()}.json":
            return f
    for f in files:
        try:
            if json.loads(f.read_text(encoding="utf-8")).get("meta", {}).get("name") == name:
                return f
        except (OSError, ValueError, AttributeError):
            continue
    return None


def _theme_file(folder: Path, name: str) -> Optional[Path]:
    """The theme's file. KiCad names a theme of its settings folder's ``colors/`` by its
    file name, and one the Plugin and Content Manager installed by its path (under
    ``3rdparty/colors``). A path that is gone (settings brought from another KiCad version
    or machine) is looked for by its file name, then by display name, in the settings'
    ``colors/`` and the version's 3rd-party themes."""
    is_path = name.lower().endswith(".json") or "/" in name or "\\" in name
    if is_path:
        path = Path(name).expanduser()
        if path.is_file():
            return path
    stem = re.split(r"[\\/]", name)[-1]
    stem = stem[:-5] if stem.lower().endswith(".json") else stem
    try:
        found = _named(sorted((folder / "colors").glob("*.json")), name, stem)
        if found is not None:
            return found
        for root in folders.third_party_dirs(folder.name):
            found = _named(sorted((root / "colors").glob("*/*.json")), name, stem)
            if found is not None:
                return found
    except OSError:
        pass
    return None


def copper_theme(kicad_version: str = "") -> Tuple[Dict[str, RGB], str]:
    """The copper colors of the PCB editor's theme, and where they came from.

    Never raises: anything that cannot be read leaves KiCad's default colors."""
    colors = dict(DEFAULT_COPPER)
    try:
        for folder in folders.settings_dirs(kicad_version):
            try:
                settings = json.loads((folder / "pcbnew.json").read_text(encoding="utf-8"))
                name = (settings.get("appearance") or {}).get("color_theme") or ""
            except (OSError, ValueError, AttributeError):
                continue
            if name in _BUILTIN:
                return colors, "KiCad default theme"
            path = _theme_file(folder, name)
            if path is None:
                return colors, f"KiCad default theme (theme {name!r} not found)"
            theme = json.loads(path.read_text(encoding="utf-8"))
            copper = (theme.get("board") or {}).get("copper") or {}
            for key, text in copper.items():
                rgb = parse_color(text)
                if rgb is not None and key in colors:
                    colors[key] = rgb
            shown = (theme.get("meta") or {}).get("name") or name
            return colors, f"KiCad theme {shown!r}"
    except Exception:  # noqa: BLE001 - colors must never stop a board loading
        log.warning("Could not read KiCad's color theme", exc_info=True)
        return dict(DEFAULT_COPPER), "KiCad default theme (theme unreadable)"
    return colors, "KiCad default theme (no KiCad settings found)"
