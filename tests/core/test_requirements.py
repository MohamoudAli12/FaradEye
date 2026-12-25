"""The dependency lists agree: requirements.txt (what KiCad installs into the plugin's venv)
is requirements-standalone.txt plus pyproject.toml's "kicad" extra (kicad-python), and
pyproject.toml's dependencies are requirements-standalone.txt plus the Altium reader."""

from pathlib import Path

import pytest

tomllib = pytest.importorskip("tomllib")      # Python 3.11+; the lists are the same anywhere

ROOT = Path(__file__).resolve().parents[2]


def _requirements(path: Path):
    lines = (line.split("#", 1)[0].strip() for line in path.read_text().splitlines())
    return {line.replace(" ", "") for line in lines if line}


def _pyproject():
    return tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]


def _altium(dependency: str) -> bool:
    return dependency.startswith("altium-monkey")


def _standalone():
    """pyproject.toml's dependencies without the Altium reader."""
    return {d.replace(" ", "") for d in _pyproject()["dependencies"] if not _altium(d)}


def test_the_plugin_gets_standalone_plus_kicad():
    project = _pyproject()
    kicad = {d.replace(" ", "") for d in project["optional-dependencies"]["kicad"]}
    assert _requirements(ROOT / "requirements.txt") == _standalone() | kicad


def test_standalone_needs_no_kicad():
    project = _pyproject()
    assert not any(d.startswith("kicad-python") for d in project["dependencies"])
    assert any(d.startswith("kicad-python") for d in project["optional-dependencies"]["kicad"])


def test_the_uv_dev_environment_is_the_plugins_plus_the_tools():
    """`uv sync` gives what KiCad installs (the kicad extra) and the lint and test tools."""
    groups = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))[
        "dependency-groups"]
    assert "faradeye[kicad]" in groups["dev"]
    assert {"include-group": "lint"} in groups["dev"]
    assert {"include-group": "test"} in groups["dev"]
    assert any(d.startswith("ruff==") for d in groups["lint"])          # pinned, as CI runs it
    assert any(d.startswith("pytest") for d in groups["test"])


def test_the_launcher_installs_what_standalone_needs():
    assert _requirements(ROOT / "requirements-standalone.txt") == _standalone()


def test_python_m_faradeye_checks_every_standalone_package():
    """faradeye/__main__.py names the module each requirement is imported under."""
    from faradeye.__main__ import _MODULES
    import_names = {"pyside6-essentials": "pyside6", "pyyaml": "yaml",
                    "sparta-solver": "sparta"}
    wanted = set()
    for line in _requirements(ROOT / "requirements-standalone.txt"):
        name = line
        for sep in "<>=!~;[":
            name = name.split(sep, 1)[0]
        wanted.add(import_names.get(name.lower(), name.lower()))
    assert {m.lower() for m in _MODULES} == wanted


def test_the_package_version_is_the_codes():
    """uv_build takes the version from pyproject.toml, the app from faradeye.__version__."""
    from faradeye import __version__
    assert _pyproject()["version"] == __version__


def test_a_package_install_reads_altium_boards():
    """pipx install faradeye brings the reader --add-altium adds, with no extra to ask for."""
    from faradeye.launcher import deps
    (reader,) = filter(_altium, _pyproject()["dependencies"])
    assert reader.split(";")[0].replace(" ", "") == deps.ALTIUM.replace(" ", "")
    assert "altium" not in _pyproject()["optional-dependencies"]
