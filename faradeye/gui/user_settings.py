"""FaradEye's own settings: folded panels, list heights, the theme, recent files, ...

Kept in an INI file on every platform (Windows ``%APPDATA%\\FaradEye\\FaradEye.ini``, elsewhere
``~/.config/FaradEye/FaradEye.ini``) instead of the registry or macOS preferences, so it is
one plain file everywhere, and ``QSettings.setPath`` moves it, which the tests rely on to keep
their settings apart from the user's.
"""

from __future__ import annotations

from qtpy.QtCore import QSettings


def user_settings() -> QSettings:
    return QSettings(QSettings.IniFormat, QSettings.UserScope, "FaradEye", "FaradEye")
