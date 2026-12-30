"""``faradeye --install-kicad-plugin``: a small plugin in KiCad's folder that runs this FaradEye."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from faradeye.__main__ import main
from faradeye.sources.kicad_ipc import folders, plugin_install

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pcm"))
from build import check_plugin_json  # noqa: E402


@pytest.fixture
def kicad(tmp_path, monkeypatch):
    """KiCad 8, 9 and 10 with settings, and FaradEye installed as a package with kipy."""
    settings = tmp_path / "settings"
    for version in ("8.0", "9.0", "10.0"):
        (settings / version).mkdir(parents=True)
        (settings / version / "pcbnew.json").write_text("{}")
    monkeypatch.setattr(folders, "config_roots", lambda: [settings])
    monkeypatch.setattr(folders, "FLATPAK", tmp_path / "flatpak")
    monkeypatch.setenv("KICAD_DOCUMENTS_HOME", str(tmp_path / "docs"))
    for name in ("KICAD9_3RD_PARTY", "KICAD10_3RD_PARTY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(plugin_install, "installed", lambda: True)
    monkeypatch.setattr(plugin_install.importlib.util, "find_spec", lambda name, *a: object())
    return tmp_path


def test_the_packages_plugin_json_is_the_plugins():
    """KiCad needs it beside the entry point, a wheel only has what is in the package."""
    assert (ROOT / "faradeye/resources/kicad_plugin.json").read_text(encoding="utf-8") == \
        (ROOT / "plugin.json").read_text(encoding="utf-8")


def test_install_then_remove(kicad, capsys):
    assert main(["--install-kicad-plugin"]) == 0
    dirs = [plugin_install.plugin_dir(v) for v in ("9.0", "10.0")]
    for d in dirs:
        assert check_plugin_json(d / "plugin.json") == []
        assert (d / "requirements.txt").is_file()            # KiCad refuses a plugin without
    assert not plugin_install.plugin_dir("8.0").exists()     # has no IPC plugins
    assert "Enable KiCad API" in capsys.readouterr().out
    assert main(["--install-kicad-plugin"]) == 0             # again, after an update
    assert main(["--remove-kicad-plugin"]) == 0
    assert not any(d.exists() for d in dirs)
    assert main(["--remove-kicad-plugin"]) == 0
    assert "no plugin to remove" in capsys.readouterr().out


def test_another_copy_stops_it_before_anything_is_written(kicad, capsys):
    pcm = folders.third_party_dirs("9.0")[0] / "plugins" / "com_github_x"
    pcm.mkdir(parents=True)
    (pcm / "plugin.json").write_text((ROOT / "plugin.json").read_text())
    assert main(["--install-kicad-plugin"]) == 2
    assert str(pcm) in capsys.readouterr().err
    assert not plugin_install.plugin_dir("10.0").exists()


def test_a_folder_of_the_users_is_left_alone(kicad):
    mine = plugin_install.plugin_dir("10.0")
    mine.mkdir(parents=True)
    (mine / "notes.txt").write_text("mine")
    assert main(["--install-kicad-plugin"]) == 2
    assert main(["--remove-kicad-plugin"]) == 0
    assert (mine / "notes.txt").is_file()


def test_what_is_missing_is_said(kicad, monkeypatch, capsys):
    monkeypatch.setattr(folders, "config_roots", lambda: [])
    assert main(["--install-kicad-plugin"]) == 2
    assert "no KiCad 9.0" in capsys.readouterr().err
    monkeypatch.setattr(plugin_install.importlib.util, "find_spec",
                        lambda name, *a: None if name == "kipy" else object())
    assert main(["--install-kicad-plugin"]) == 2
    assert "faradeye[kicad]" in capsys.readouterr().err
    monkeypatch.setattr(plugin_install, "installed", lambda: False)
    assert main(["--install-kicad-plugin"]) == 2
    assert "own folder" in capsys.readouterr().err


@pytest.mark.skipif(sys.platform == "win32", reason="a shell script stands in for Python")
def test_the_button_starts_the_installed_faradeye(tmp_path):
    """On its own Python, with KiCad's connection but not KiCad's Python settings."""
    python = tmp_path / "it's python"
    python.write_text('#!/bin/sh\necho "$@"; echo "$KICAD_API_SOCKET|$PYTHONPATH|$PYTHONHOME"\n')
    python.chmod(0o755)
    plugin_install.write(tmp_path / "p", python)
    entry = tmp_path / "p" / json.loads(
        (tmp_path / "p" / "plugin.json").read_text())["actions"][0]["entrypoint"]
    env = dict(os.environ, KICAD_API_SOCKET="ipc://x", PYTHONPATH="/kicad")
    out = subprocess.run([sys.executable, str(entry)], env=env, capture_output=True, text=True)
    assert out.stdout.splitlines() == ["-m faradeye.plugin_entry", "ipc://x||"], out.stderr
    python.unlink()
    out = subprocess.run([sys.executable, str(entry)], env=env, capture_output=True, text=True)
    assert out.returncode == 1 and "no longer installed" in out.stderr
