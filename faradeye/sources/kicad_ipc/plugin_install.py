"""``faradeye --install-kicad-plugin``: the FaradEye button in KiCad for a FaradEye installed as a
package (pipx, ``uv tool``, pip).

pip cannot do this itself: installing a wheel runs no code, and KiCad looks for plugins only
in its own folders. So this writes a small plugin into the ``plugins`` folder of each KiCad
version the user has run: plugin.json, its icons, a requirements.txt with nothing in it (KiCad
refuses a plugin without one), and an entry point that starts the FaradEye that wrote it. The
button and the standalone app are then one install, updated together.
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path
from typing import List, Optional

from faradeye.launcher.paths import RESOURCES
from faradeye.launcher.shortcut import installed, windowed_python
from faradeye.sources.kicad_ipc import folders

FOLDER = "FaradEye"
MIN_KICAD = (9, 0)
#: In the entry point of the plugins written here, and so what tells them from any other.
MARKER = "Written by faradeye --install-kicad-plugin"

_REQUIREMENTS = "# Nothing to install: the button runs the FaradEye installed with pipx, uv or pip.\n"

_ENTRY = '''"""{marker}: starts the installed FaradEye.

``faradeye --remove-kicad-plugin`` takes this folder away."""

import os
import subprocess
import sys

PYTHON = {python!r}

if not os.path.isfile(PYTHON):
    sys.exit("FaradEye is no longer installed at " + PYTHON + ". Install it again and run: "
             "faradeye --install-kicad-plugin")
# KiCad's settings for its own Python; FaradEye runs on another.
env = {{k: v for k, v in os.environ.items()
       if k not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV")}}
command = [PYTHON, "-m", "faradeye.plugin_entry", *sys.argv[1:]]
if sys.platform == "win32":
    sys.exit(subprocess.call(command, env=env, creationflags=subprocess.CREATE_NO_WINDOW))
os.execve(PYTHON, command, env)
'''


class PluginError(RuntimeError):
    pass


def _manifest() -> dict:
    # Not named plugin.json: KiCad loads every file of that name, however deep in the plugin.
    return json.loads((RESOURCES / "kicad_plugin.json").read_text(encoding="utf-8"))


def kicad_versions() -> List[str]:
    """The KiCad versions ("10.0") with settings here that can run the plugin, newest first.
    Not the Flatpak's: its sandbox cannot start a program outside it."""
    names = {d.name for d in folders.settings_dirs() if folders.FLATPAK not in d.parents}
    return sorted((n for n in names if folders.version_key(n) >= MIN_KICAD),
                  key=folders.version_key, reverse=True)


def plugin_dir(version: str) -> Path:
    return folders.user_dir(version) / "plugins" / FOLDER


def is_ours(folder: Path) -> bool:
    """Whether ``folder`` is a plugin written here, not a checkout or a link to one."""
    if folder.is_symlink():
        return False
    try:
        return MARKER in (folder / _manifest()["actions"][0]["entrypoint"]).read_text(
            encoding="utf-8")
    except (OSError, ValueError):
        return False


def other_copy(version: str) -> Optional[Path]:
    """Another FaradEye plugin KiCad ``version`` would load, such as the Plugin and Content
    Manager's: KiCad cannot tell two with one identifier apart."""
    identifier = _manifest()["identifier"]
    for root in [folders.user_dir(version), *folders.third_party_dirs(version)]:
        for file in sorted((root / "plugins").glob("*/plugin.json")):
            try:
                found = json.loads(file.read_text(encoding="utf-8")).get("identifier")
            except (OSError, ValueError, AttributeError):
                continue
            if found == identifier and not is_ours(file.parent):
                return file.parent
    return None


def write(folder: Path, python: Path) -> None:
    """The plugin in ``folder``, started with ``python``; replaces one written before."""
    if (folder.exists() or folder.is_symlink()) and not is_ours(folder):
        raise PluginError(f"{folder} is already there and was not made by FaradEye")
    manifest = _manifest()
    folder.mkdir(parents=True, exist_ok=True)
    for action in manifest["actions"]:
        # First, so that a folder left half written is still known as ours.
        (folder / action["entrypoint"]).write_text(
            _ENTRY.format(marker=MARKER, python=str(python)), encoding="utf-8")
        for key in ("icons-light", "icons-dark"):
            action[key] = [Path(icon).name for icon in action[key]]
            for name in action[key]:
                shutil.copyfile(RESOURCES / name, folder / name)
    (folder / "requirements.txt").write_text(_REQUIREMENTS, encoding="utf-8")
    (folder / "plugin.json").write_text(json.dumps(manifest, indent=4) + "\n", encoding="utf-8")


def install() -> List[Path]:
    """Add the button to every KiCad found; returns the folders written. Raises PluginError,
    having written nothing if any KiCad already has another FaradEye."""
    if not installed():
        raise PluginError("this FaradEye runs from its own folder, not an installed package. Put "
                          "that folder in KiCad's plugins folder instead")
    if importlib.util.find_spec("kipy") is None:
        raise PluginError('FaradEye was installed without what it needs to talk to KiCad. Install '
                          'it with the kicad extra: pipx install --force "faradeye[kicad]" (or uv '
                          'tool install "faradeye[kicad]")')
    versions = kicad_versions()
    if not versions:
        raise PluginError("no KiCad 9.0 or later was found. Open its PCB editor once, then try "
                          "again (the Flatpak KiCad cannot start an installed FaradEye: use its "
                          "Plugin and Content Manager)")
    for version in versions:
        other = other_copy(version)
        if other is not None:
            raise PluginError(f"KiCad {version} already has FaradEye, in {other}. Uninstall that one "
                              "first (in the Plugin and Content Manager, if it came from there)")
    python = Path(sys.executable)
    if sys.platform == "win32":
        python = windowed_python(python)
    written = [plugin_dir(v) for v in versions]
    for folder in written:
        write(folder, python)
    return written


def uninstall() -> List[Path]:
    """Take away the plugins :func:`install` wrote, and nothing else; returns their folders."""
    found = [f for f in map(plugin_dir, kicad_versions()) if is_ours(f)]
    for folder in found:
        shutil.rmtree(folder)
    return found


def run(remove: bool = False) -> int:
    """The command line's --install-kicad-plugin and --remove-kicad-plugin."""
    try:
        done = uninstall() if remove else install()
    except (PluginError, OSError) as e:
        print(f"The KiCad plugin was not {'removed' if remove else 'installed'}: {e}",
              file=sys.stderr)
        return 2
    for folder in done:
        print(f"{'Removed' if remove else 'Installed'} {folder}")
    if remove:
        print("Restart KiCad's PCB editor." if done else "There was no plugin to remove.")
    else:
        print("In KiCad, tick Preferences > Plugins > Enable KiCad API, then restart the PCB "
              "editor. The FaradEye button appears on its toolbar.")
    return 0
