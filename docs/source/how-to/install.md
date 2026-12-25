(install)=
# Install FaradEye

FaradEye is one Python package that runs two ways. As a **KiCad plugin** it reads the board
open in the PCB editor, and KiCad installs its dependencies. **Standalone** it opens board
files and schematics with no KiCad needed. Both read and write the same setup files, so you
can install both and switch freely.

## As a KiCad plugin

You need **KiCad 9.0 or later** and a **Python 3.10–3.13** for KiCad to run plugins with.

1. In KiCad, enable **Preferences → Plugins → Enable KiCad API**.
2. Open the **Plugin and Content Manager**, find **FaradEye**, and click **Install**. (Or
   *Install from File…* with the `…-pcm.zip` from a
   [release](https://github.com/MohamoudAli12/FaradEye/releases/latest).)
3. Restart the PCB editor. KiCad builds the plugin's Python environment in the background;
   the first time downloads PySide6 and VTK and takes a few minutes. The **FaradEye** button
   appears on the toolbar when it is ready.

If the button never appears, right-click the action in *Preferences → Plugins* and choose
*Recreate Plugin Environment*.

:::{dropdown} Python on each platform
- **Windows**: KiCad brings its own Python. Nothing to do.
- **Linux**: KiCad uses the system Python. On a distribution with a Python newer than 3.13,
  pip compiles some packages: install `build-essential python3-dev` (or your distribution's
  equivalent) first.
- **macOS**: KiCad's bundled Python is too old. Install Python 3.12 (python.org or Homebrew)
  and choose it as the **Python interpreter** in *Preferences → Plugins*.
:::

:::{dropdown} Older KiCad 9 releases
Before 9.0.3, KiCad cannot say which layers a plated pad has copper on, so FaradEye keeps
such pads on every layer and warns in its log. 9.0.0 cannot report net classes.
:::

:::{dropdown} Install from a source checkout instead
Put the repository in KiCad's plugins folder as `FaradEye`, by cloning it there or linking
it. The folder is `~/.local/share/kicad/<version>/plugins` on Linux,
`~/Documents/KiCad/<version>/plugins` on macOS and Windows (on Windows, through
`[Environment]::GetFolderPath('MyDocuments')`, which may be redirected to OneDrive).
:::

## Standalone, from PyPI

With [pipx](https://pipx.pypa.io) or [uv](https://docs.astral.sh/uv/):

```sh
pipx install faradeye        # or: uv tool install faradeye
faradeye
```

The first start adds FaradEye to the Start menu, the applications menu or `~/Applications`;
`faradeye --create-shortcut` adds it again. `pipx upgrade faradeye` updates it.

### The KiCad button from the same install

One install can serve both, with one set of packages to download and update. Install the
`kicad` extra, then add the button:

```sh
pipx install "faradeye[kicad]"        # or: uv tool install "faradeye[kicad]"
faradeye --install-kicad-plugin
```

This adds a small plugin that starts the installed FaradEye to every KiCad 9.0 or later you
have opened the PCB editor of. In KiCad, enable **Preferences → Plugins → Enable KiCad API**
and restart the PCB editor. Afterwards:

- `pipx upgrade faradeye` updates the app and the button together.
- Run `faradeye --install-kicad-plugin` again after installing a new KiCad version, or if
  FaradEye's environment moves.
- Run `faradeye --remove-kicad-plugin` before `pipx uninstall faradeye`, which leaves the
  button behind.

If FaradEye is already installed from the Plugin and Content Manager, uninstall it there
first. The Flatpak KiCad cannot start programs outside its sandbox: use the Plugin and Content
Manager with it.

## Standalone, from the release zip

This path needs no package manager: a launcher sets FaradEye up in an environment of its
own.

1. Install **Python 3.10–3.13**. On Linux, also install `python3-venv` and, for the setup
   window, `python3-tk`.
2. Unzip `FaradEye-<version>.zip` from the
   [latest release](https://github.com/MohamoudAli12/FaradEye/releases/latest) anywhere.
3. Start the launcher: double-click `faradeye_launcher.pyw` on Windows, or run
   `python3 faradeye_launcher.py`.

The first start shows every package it will install, with its download size; nothing is
installed until you click **Install**. The environment lives outside the FaradEye folder, in
your user's application data (`FARADEYE_HOME` moves it), so the folder can be replaced by a
newer release without reinstalling.

Later, **Dependencies…** on the start screen (or **About → Manage dependencies…**) reopens
the setup. The launcher's own options do the same from a terminal; run
`python3 faradeye_launcher.py --help` to list them. If setup fails, the launcher says why,
and everything the installer printed is in the `logs` folder beside the environment.

## Optional: PARDISO as a backup solver

FaradEye solves with SPARTA, a multithreaded direct solver installed with it on every
platform. The optional `pypardiso` package adds Intel MKL's PARDISO as a backup: FaradEye
uses it only if SPARTA cannot load or fails on a system, before falling back to SciPy's
single-threaded solver. It is a few hundred MB to download and exists only for x86-64
Windows and Linux.

The plugin gets it with its other requirements. The release-zip launcher installs it by
default, with an opt-out. **About → Copy version info** says which solver is in use, and a
solver that cannot load is named in the log. See {doc}`/explanation/solvers`.

## Altium Designer boards

Opening `.PcbDoc` and `.PrjPcb` files needs the `altium-monkey` package, which needs
**Python 3.12 or newer**.

- **From PyPI**, `pipx install faradeye` includes it. On Python 3.10 or 3.11 FaradEye installs
  without it; use `pipx install --python 3.12 faradeye`.
- **From the release zip** it is optional: open an Altium board and answer **Yes** when
  FaradEye offers to install it, or run `python3 faradeye_launcher.py --add-altium`.

altium-monkey is AGPL-3.0, which is compatible with FaradEye's GPL.

## Check it works

Open the **Multiphase buck** example from the start screen and solve it, as in
{doc}`/tutorials/power-integrity`. If anything goes wrong, see
{doc}`troubleshooting`.
