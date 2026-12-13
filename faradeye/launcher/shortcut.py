"""Start standalone FaradEye like any other app, by an icon of its own instead of a Python file
(#127). A ``.py`` file cannot carry an icon of its own on any platform, so:

* Windows: the launcher keeps a ``FaradEye.lnk`` in the FaradEye folder, next to
  ``faradeye_launcher.pyw``, so there is a FaradEye icon to double-click from the first start on,
  and marks the folder so Explorer shows its ``desktop.ini`` icon. ``--create-shortcut``
  puts FaradEye in the Start menu too. Both shortcuts carry FaradEye's AppUserModelID, so a pin and
  the running FaradEye share one taskbar button.
* Linux: ``--create-shortcut`` adds a ``faradeye.desktop`` entry to the applications menu.
* macOS: ``--create-shortcut`` makes a small ``FaradEye.app`` in ``~/Applications`` that runs
  the launcher.

Each runs this folder's launcher with the Python that is running it now. FaradEye installed
as a package (pip, pipx, ``uv tool``) has no launcher: its shortcut runs ``python -m faradeye``
instead, and ``faradeye`` makes it on the first start (:func:`create_once`). Standard library
only."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import List, Mapping, Optional, Tuple

from faradeye.launcher.paths import FARADEYE_ROOT, RESOURCES, data_dir
from faradeye.launcher.system import child_kwargs


class ShortcutError(RuntimeError):
    pass


def installed(root: Path = FARADEYE_ROOT) -> bool:
    """FaradEye installed as a package (pip, pipx, uv tool), with no launcher beside it."""
    return not (root / "faradeye_launcher.py").is_file()


def start_args(root: Path = FARADEYE_ROOT, windowed: bool = False) -> List[str]:
    """What a shortcut gives Python: this folder's launcher (``.pyw`` with no console), or
    the installed package."""
    if installed(root):
        return ["-m", "faradeye"]
    return [str(root / ("faradeye_launcher.pyw" if windowed else "faradeye_launcher.py"))]


def command_line(args: List[str]) -> str:
    """``args`` as one command line, each quoted (Windows and .desktop Exec read it so)."""
    return " ".join(f'"{a}"' for a in args)


def windows_path(environ: Optional[Mapping[str, str]] = None) -> Path:
    env = os.environ if environ is None else environ
    base = env.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
    return Path(base) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "FaradEye.lnk"


def folder_lnk(root: Path = FARADEYE_ROOT) -> Path:
    """The shortcut kept in the FaradEye folder (Windows)."""
    return root / "FaradEye.lnk"


def linux_path(environ: Optional[Mapping[str, str]] = None) -> Path:
    env = os.environ if environ is None else environ
    base = Path(env["XDG_DATA_HOME"]) if env.get("XDG_DATA_HOME") else \
        Path.home() / ".local" / "share"
    return base / "applications" / "faradeye.desktop"


def mac_path(home: Optional[Path] = None) -> Path:
    return (home or Path.home()) / "Applications" / "FaradEye.app"


# The values go in through the environment, so no path ever has to be quoted for PowerShell.
_PS = ("$s = (New-Object -ComObject WScript.Shell).CreateShortcut($env:FARADEYE_LNK); "
       "$s.TargetPath = $env:FARADEYE_TARGET; $s.Arguments = $env:FARADEYE_ARGS; "
       "$s.WorkingDirectory = $env:FARADEYE_DIR; "
       "if ($env:FARADEYE_ICON) { $s.IconLocation = $env:FARADEYE_ICON }; "
       "$s.Description = 'FaradEye power integrity analysis (standalone)'; $s.Save()")


def desktop_entry(python: str, root: Path = FARADEYE_ROOT) -> str:
    return "\n".join([
        "[Desktop Entry]",
        "Type=Application",
        "Name=FaradEye",
        "Comment=Power integrity analysis of PCBs (standalone)",
        f"Exec={command_line([python, *start_args(root)])} %f",
        *([f"Icon={icon}"] if (icon := RESOURCES / "faradeye_256.png").is_file() else []),
        "Terminal=false",
        "StartupWMClass=FaradEye",            # the launcher's and FaradEye's windows
        "Categories=Science;Engineering;Electronics;",
        "",
    ])


def windows_target(root: Path) -> Tuple[Path, str]:
    """(program, arguments): FaradEye with no console, by this Python."""
    return windowed_python(Path(sys.executable)), command_line(start_args(root, windowed=True))


def windowed_python(python: Path) -> Path:
    """Windows: the ``pythonw.exe`` beside ``python``, which opens no console, if there is one."""
    pythonw = python.with_name("pythonw.exe")
    return pythonw if pythonw.is_file() else python


def _ico() -> str:
    """The shortcut's icon, or "" for Windows' default when there is none."""
    ico = RESOURCES / "faradeye.ico"
    return str(ico) if ico.is_file() else ""


def _write_lnk(path: Path, root: Path) -> None:
    target, args = windows_target(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, FARADEYE_LNK=str(path), FARADEYE_TARGET=str(target), FARADEYE_ARGS=args,
               FARADEYE_DIR=str(root), FARADEYE_ICON=_ico())
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", _PS],
                             env=env, capture_output=True, text=True, timeout=60,
                             **child_kwargs())
    except (OSError, subprocess.SubprocessError) as e:
        raise ShortcutError(f"could not run PowerShell: {e}") from e
    if out.returncode != 0 or not path.is_file():
        raise ShortcutError((out.stderr or out.stdout).strip()[-300:] or "PowerShell failed")
    try:
        from faradeye.launcher.appid import set_shortcut_app_id
        set_shortcut_app_id(path)
    except Exception:  # noqa: BLE001 - the shortcut works without; a pin gets its own button
        pass


def icns(images: List[Tuple[str, bytes]]) -> bytes:
    """A macOS .icns of PNG images, given as ``(type, png bytes)``; ``ic08`` is 256 px."""
    body = b"".join(kind.encode("ascii") + (8 + len(data)).to_bytes(4, "big") + data
                    for kind, data in images)
    return b"icns" + (8 + len(body)).to_bytes(4, "big") + body


def info_plist() -> str:
    from faradeye.launcher.appid import APP_ID
    keys = [("CFBundleName", "FaradEye"), ("CFBundleDisplayName", "FaradEye"),
            ("CFBundleIdentifier", APP_ID + ".launcher"), ("CFBundleExecutable", "FaradEye"),
            ("CFBundleIconFile", "faradeye"), ("CFBundlePackageType", "APPL"),
            ("CFBundleInfoDictionaryVersion", "6.0")]
    rows = "".join(f"  <key>{k}</key>\n  <string>{v}</string>\n" for k, v in keys)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" '
            '"http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n'
            f'<plist version="1.0">\n<dict>\n{rows}'
            '  <key>NSHighResolutionCapable</key>\n  <true/>\n</dict>\n</plist>\n')


def mac_script(python: str, root: Path = FARADEYE_ROOT) -> str:
    """What the app runs. No arguments are passed on: old macOS adds a ``-psn_...`` one."""
    def quote(text: str) -> str:
        return "'" + text.replace("'", "'\\''") + "'"
    return f"#!/bin/sh\nexec {' '.join(quote(a) for a in [python, *start_args(root, windowed=True)])}\n"


def _write_app(app: Path, root: Path) -> None:
    contents = app / "Contents"
    (contents / "MacOS").mkdir(parents=True, exist_ok=True)
    (contents / "Resources").mkdir(parents=True, exist_ok=True)
    (contents / "Info.plist").write_text(info_plist(), encoding="utf-8")
    exe = contents / "MacOS" / "FaradEye"
    exe.write_text(mac_script(sys.executable, root), encoding="utf-8")
    exe.chmod(0o755)
    png = RESOURCES / "faradeye_256.png"
    if png.is_file():
        (contents / "Resources" / "faradeye.icns").write_bytes(icns([("ic08", png.read_bytes())]))
    os.utime(app)                       # Finder looks at a changed bundle's icon again


def create(platform: Optional[str] = None, root: Path = FARADEYE_ROOT,
           home: Optional[Path] = None) -> Path:
    """Make the shortcut; returns where it is. Raises ShortcutError."""
    platform = platform or sys.platform
    if platform == "win32":
        path = windows_path()
        _write_lnk(path, root)
        return path
    try:
        if platform.startswith("linux"):
            path = linux_path()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(desktop_entry(sys.executable, root), encoding="utf-8")
            return path
        if platform == "darwin":
            path = mac_path(home)
            _write_app(path, root)
            return path
    except OSError as e:
        raise ShortcutError(str(e)) from e
    raise ShortcutError(f"making a shortcut is not supported on {platform}; start FaradEye with "
                        f"python3 {command_line(start_args(root))}")


def create_once(root: Path = FARADEYE_ROOT, done: Optional[Path] = None) -> Optional[Path]:
    """The first start of an installed FaradEye puts it in the applications menu, once:
    ``done`` remembers it was tried, so a shortcut the user deleted stays deleted. Returns
    where it is, or None if nothing was made. Never raises."""
    if not installed(root):
        return None                 # run from its folder: the launcher's shortcuts serve
    done = done or data_dir() / "shortcut-made.txt"
    if done.is_file():
        return None
    try:
        done.parent.mkdir(parents=True, exist_ok=True)
        done.write_text(sys.executable, encoding="utf-8")
        return create(root=root)
    except (ShortcutError, OSError):
        return None


def keep_folder_icon(root: Path = FARADEYE_ROOT, stamp: Optional[Path] = None) -> None:
    """Windows: a FaradEye.lnk in the FaradEye folder, and the folder shown with the FaradEye icon.
    Made again only when it is missing or the folder or the Python changed (``stamp``
    remembers which), so a PowerShell start is needed only then. Never raises: the .pyw
    still works without it (a read-only folder, no PowerShell)."""
    if sys.platform != "win32":
        return
    try:
        _mark_custom_folder(root)
    except Exception:  # noqa: BLE001 - cosmetic
        pass
    lnk = folder_lnk(root)
    want = "\n".join(str(p) for p in (root, *windows_target(root)))
    try:
        if lnk.is_file() and stamp is not None and stamp.is_file() \
                and stamp.read_text(encoding="utf-8") == want:
            return
        _write_lnk(lnk, root)
        if stamp is not None:
            stamp.parent.mkdir(parents=True, exist_ok=True)
            stamp.write_text(want, encoding="utf-8")
    except (ShortcutError, OSError):
        pass


def _mark_custom_folder(root: Path) -> None:
    """Explorer reads a folder's desktop.ini (its icon) only when the folder is marked
    read-only or system and the file is hidden and system; git and unzipping set neither."""
    import ctypes

    ini = root / "desktop.ini"
    if not ini.is_file():
        return
    k32 = ctypes.windll.kernel32
    k32.GetFileAttributesW.restype = ctypes.c_uint32
    hidden_system, invalid = 0x2 | 0x4, 0xFFFFFFFF
    attrs = k32.GetFileAttributesW(str(ini))
    if attrs != invalid and attrs & hidden_system != hidden_system:
        k32.SetFileAttributesW(str(ini), attrs | hidden_system)
    folder = k32.GetFileAttributesW(str(root))
    if folder != invalid and not folder & (0x1 | 0x4):        # neither read-only nor system
        ctypes.windll.shlwapi.PathMakeSystemFolderW(str(root))
        # SHCNE_UPDATEDIR, SHCNF_PATHW: Explorer redraws the folder with its icon
        ctypes.windll.shell32.SHChangeNotify(0x00001000, 0x0005, str(root), None)
