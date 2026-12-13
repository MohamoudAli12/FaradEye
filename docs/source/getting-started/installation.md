# Installation

FaradEye runs two ways, from the same folder:

* **As a KiCad plugin**, the main way: click the **FaradEye** button in the PCB editor and FaradEye
  reads the board open there. For this, the FaradEye folder **must be in KiCad's plugins
  folder**, and KiCad installs its dependencies.
* **Standalone**: FaradEye started on its own, with its launcher, opens board files and needs
  no KiCad. The folder can be **anywhere**; the launcher installs the dependencies on the
  first start. It opens KiCad 7 to 10 board files (`.kicad_pcb`), ODB++ jobs, HyperLynx
  files (`.hyp`), Altium Designer boards (`.PcbDoc`, `.PrjPcb`; an optional add-on, see
  below) and FaradEye snapshots (`.faradeye.json.gz`). Reading CCE files is on the way
  ([#143](https://github.com/MohamoudAli12/FaradEye/issues/143)).

## As a KiCad plugin

### Requirements

* **KiCad 9.0 or later.** Developed on KiCad 10 and confirmed on KiCad 9. Before 9.0.3,
  KiCad cannot say which layers a plated pad has copper on, so pads are kept on every layer
  (FaradEye warns in its log), and 9.0.0 cannot report net classes.
* **Python 3.10 to 3.13**, the one KiCad runs plugins with (some dependencies have no
  prebuilt packages for Python 3.14 yet).
  * **Windows:** KiCad's own Python 3.11. Nothing to do.
  * **Linux:** KiCad uses the system Python. On a distribution with Python 3.14 (Ubuntu
    26.04, Fedora 43), pip has to compile some packages, which needs
    `sudo apt install build-essential python3-dev` or similar.
  * **macOS:** KiCad bundles Python 3.9, which is too old. Install Python 3.12 (for
    example from python.org or Homebrew) and select it as the **Python interpreter** in
    *Preferences → Plugins*.

### Steps

1. In KiCad, enable **Preferences → Plugins → Enable KiCad API**.
2. Clone, link (or copy) this repo into your KiCad plugins folder, or uncompress the release source zip. The examples use KiCad 10's
   folder: for KiCad 9, put `9.0` in place of `10.0`. On Windows, KiCad uses your
   *Documents* folder, which may be redirected to OneDrive:

   ```powershell
   $plug = "$([Environment]::GetFolderPath('MyDocuments'))\KiCad\10.0\plugins"
   New-Item -ItemType Junction -Path "$plug\FaradEye" -Target "<path to this repo>"
   ```

   On macOS the folder is `~/Documents/KiCad/10.0/plugins`, and on Linux
   `~/.local/share/kicad/10.0/plugins`:

   ```sh
   ln -s "<path to this repo>" ~/Documents/KiCad/10.0/plugins/FaradEye          # macOS
   ln -s "<path to this repo>" ~/.local/share/kicad/10.0/plugins/FaradEye       # Linux
   ```

   Or, without git, download `FaradEye-<version>.zip` from the
   [latest release](https://github.com/MohamoudAli12/FaradEye/releases/latest) and unzip it into the
   plugins folder, which gives `plugins/FaradEye`.

3. Restart the PCB editor. KiCad builds the plugin venv in the background; the first time this
   downloads PySide6 and VTK, so give it a few minutes. The **FaradEye** toolbar button appears
   once the venv is ready. If it never appears, right-click the action in
   *Preferences → Plugins* and choose *Recreate Plugin Environment*.

## Standalone

**From PyPI**, with [pipx](https://pipx.pypa.io) (or `uv tool install faradeye`):

```sh
pipx install faradeye
faradeye
```

The first start adds FaradEye to the Start menu (Windows), the applications menu (Linux) or
`~/Applications` (macOS), so after that it starts like any other app; `faradeye
--create-shortcut` adds it again. `pipx upgrade faradeye` updates it. `pipx install
"faradeye[kicad]"` adds what reading the board from a running KiCad needs. This installs the
standalone app only: FaradEye's button in KiCad comes from the plugin.

**From the release zip**, with a setup window that installs the packages:

1. Install **Python 3.10 to 3.13** if you do not have one (from
   [python.org](https://www.python.org/downloads/), or your package manager). On Linux, add
   `python3-venv` (Debian, Ubuntu) and, for the setup window, `python3-tk`.
2. Put the FaradEye folder anywhere: clone this repo, or unzip `FaradEye-<version>.zip` from the
   [latest release](https://github.com/MohamoudAli12/FaradEye/releases/latest).
3. Start FaradEye with its launcher: double-click **`faradeye_launcher.pyw`** (Windows), or run

   ```sh
   python faradeye_launcher.py                      # or: python faradeye_launcher.py <board>.faradeye.json.gz
   ```

   On Windows the first start leaves a **FaradEye** shortcut next to it. On Linux and macOS, run
   `python3 faradeye_launcher.py --create-shortcut` once to add FaradEye to the applications menu
   (Linux) or `~/Applications` (macOS).

The first start sets up FaradEye. The setup window lists every package FaradEye will install with
its size (about 254 MB to download on Windows), and nothing is installed until you click
**Install**. On Windows and Linux x86-64 it also offers
[PARDISO](#optional-faster-solves-on-large-boards-windows-and-linux-x86-64). Everything goes
into an environment of FaradEye's own, outside the FaradEye folder (`FARADEYE_HOME` puts it elsewhere):

| | FaradEye's environment |
|---|---|
| Windows | `%LOCALAPPDATA%\FaradEye` |
| macOS | `~/Library/Application Support/FaradEye` |
| Linux | `~/.local/share/faradeye` |

![The launcher's setup window on a first start: every package with its size, and the optional PARDISO solver](/images/launcher_setup.png)

Use **Open…** to open a board and **Reload** to read it again. KiCad boards keep the same
setup file standalone and in the plugin. FaradEye uses the zone fills saved in the file, so
**fill the zones in KiCad (B) and save** before opening a `.kicad_pcb`. ODB++ jobs and
HyperLynx files share a board's setup when exported next to it with the same name
(`Board.zip`, `Board.hyp`). The {doc}`user guide </getting-started/overview>` lists what each format does
and does not carry.

To change the setup later, use **About → Manage dependencies…** in FaradEye, or the launcher:

```sh
python faradeye_launcher.py --setup              # the setup window again (add or remove PARDISO)
python faradeye_launcher.py --add-pardiso        # or --remove-pardiso, without questions
python faradeye_launcher.py --add-altium         # or --remove-altium: open Altium boards
python faradeye_launcher.py --repair             # reinstall everything from scratch
python faradeye_launcher.py --reset              # delete FaradEye's environment
python faradeye_launcher.py --create-shortcut    # add FaradEye to the Start menu / app menu / ~/Applications
```

If setup fails, the launcher says why; everything the installer printed is in the `logs`
folder next to the environment.

## Optional: Altium Designer boards

Standalone FaradEye opens Altium boards with the optional
[`altium-monkey`](https://pypi.org/project/altium-monkey/) package, which reads `.PcbDoc`
files directly: no Altium, no export. It needs **Python 3.12 or newer** and is not installed
by default. Add it with the launcher:

```sh
python faradeye_launcher.py --add-altium
```

or, opening a `.PcbDoc` without it, answer **Yes** when FaradEye offers to install it (FaradEye
closes, the launcher installs it, and FaradEye opens again). A later setup keeps it;
`--remove-altium` takes it out. In a development checkout, `uv sync` installs it (it is the
`altium` extra: `pip install "faradeye[altium]"`).

altium-monkey is licensed under the AGPL-3.0, which is compatible with FaradEye's GPL-3.0; it
brings about eight packages with it (Pillow, HarfBuzz and FreeType bindings, lxml and
wn-geometer, which turns the embedded STEP models into triangles for the 3D view).

## Optional: faster solves on large boards (Windows and Linux, x86-64)

If the optional [`pypardiso`](https://pypi.org/project/pypardiso/) package is installed,
FaradEye solves with Intel MKL's multithreaded PARDISO solver in place of SciPy's
single-threaded one. On a 645k-unknown rail one solve drops from about 8 s to 1.2 s. Small
boards gain little. It costs about 210 MB of download on Windows (320 MB on Linux) and
there are no MKL packages for macOS or ARM.

The KiCad plugin gets it with its other requirements, installed by KiCad into the plugin's
environment. Standalone, the launcher's first setup installs it by default, with an
opt-out. *About → Manage dependencies…* adds or removes it later (in the plugin, removed it
is also left unused, since KiCad puts it back when it reloads the plugin), and *About → Copy version info* shows which solver is in use. If
PARDISO cannot load, FaradEye falls back to SciPy and says so in the log.
