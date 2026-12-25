<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/MohamoudAli12/FaradEye/main/docs/source/_static/logo/faradeye_logo_name_on_dark.svg">
    <img src="https://raw.githubusercontent.com/MohamoudAli12/FaradEye/main/docs/source/_static/logo/faradeye_logo_name_on_light.svg" alt="FaradEye: Power &amp; Signal Integrity" height="160">
  </picture>
</p>

<h1 align="center">FaradEye</h1>

<p align="center"><b>Power and signal integrity for your PCB, field-solved from the layout, in 3D.</b></p>

<p align="center">
  <a href="https://github.com/MohamoudAli12/FaradEye/actions/workflows/ci.yml"><img src="https://github.com/MohamoudAli12/FaradEye/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/MohamoudAli12/FaradEye/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-GPLv3-blue.svg" alt="License: GPL v3"></a>
  <a href="#install"><img src="https://img.shields.io/badge/KiCad-9.0%2B-314cb0.svg?logo=kicad&logoColor=white" alt="KiCad 9.0+"></a>
  <a href="#install"><img src="https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg" alt="Platform: Windows | Linux | macOS"></a>
  <a href="#install"><img src="https://img.shields.io/badge/python-3.10%E2%80%933.13-3776ab.svg?logo=python&logoColor=white" alt="Python 3.10–3.13"></a>
  <a href="https://mohamoudali12.github.io/FaradEye/"><img src="https://img.shields.io/badge/docs-online-2e7d32.svg" alt="Documentation"></a>
</p>

FaradEye reads a board's copper, stackup, pads, vias and parts, meshes the copper and solves
what happens on it. It answers the questions a layout review asks but a DRC cannot:

- **Does every chip get its voltage?** DC drop, current density, via current and copper
  temperature, PASS/FAIL per load, regulator and via.
- **Is the decoupling good enough?** The power distribution network's impedance seen from a
  chip's pins, against its target, with the transient droop that follows.
- **How much switcher noise lands on that trace?** A buck or boost converter's switching
  noise coupled onto signal nets, split by mechanism and judged against the receiver's margin.
- **Will this link work?** Impedance, return path and crosstalk for every signal net, and
  S-parameters, TDR, eye and COM for a USB, PCIe, DDR or custom channel.

Every result is drawn on a rotatable 3D model of the board and written to a report you can
send to anyone. FaradEye runs as a **KiCad 9/10 plugin**, or **on its own** with KiCad,
ODB++, HyperLynx and Altium board files, plus a schematic editor for sketching a channel
before there is a layout.

![The FaradEye board window in dark mode: the multiphase buck example solved in DC, with current-density streamlines converging on the load's ball grid](https://raw.githubusercontent.com/MohamoudAli12/FaradEye/main/docs/source/images/hero-current-density.png)

> **Status: 0.10.0, alpha.** Results are an engineering estimate: sanity-check anything
> surprising. FaradEye is a fork of [KiPI](https://github.com/drewsum/KiPI) by Drew Maatman,
> extended with signal integrity.
> [Changelog](https://github.com/MohamoudAli12/FaradEye/blob/main/docs/CHANGELOG.md).

## Install

Pick the one that matches how you work. All three share the same setup files, so you can
switch at any time.

| You want | Install | Then |
|---|---|---|
| A button in KiCad's PCB editor | KiCad **Plugin and Content Manager** → search *FaradEye* → *Install*. Enable *Preferences → Plugins → Enable KiCad API* first. | Restart the PCB editor; the button appears once KiCad has built the plugin's environment (a few minutes the first time). |
| The standalone app, from PyPI | `pipx install faradeye` (or `uv tool install faradeye`) | Run `faradeye`. The first start adds it to your applications menu. Opens Altium boards too, on Python 3.12 or newer. |
| The standalone app, from a release zip | Unzip [`FaradEye-<version>.zip`](https://github.com/MohamoudAli12/FaradEye/releases/latest) anywhere, with Python 3.10–3.13 installed | Run `faradeye_launcher.pyw` (Windows) or `python3 faradeye_launcher.py`. A setup window lists what it will download before installing anything. |

To get the KiCad button and the standalone app from one install: `pipx install "faradeye[kicad]"`,
then `faradeye --install-kicad-plugin`.

Platform notes (macOS's Python for KiCad, Linux build tools, the optional PARDISO solver,
Altium support) are in the
[installation guide](https://mohamoudali12.github.io/FaradEye/how-to/install.html).

## Try it in two minutes

Standalone FaradEye opens on a start screen with examples you can open in one click:

![The start screen: a Schematic card and a Board card, recent files, and three examples](https://raw.githubusercontent.com/MohamoudAli12/FaradEye/main/docs/source/images/start-screen.png)

- **Multiphase buck**: a 4-phase 12 V → 0.9 V, 40 A core rail with its power tree, loads,
  capacitors and probes already set up. Click **Solve all** for DC, then switch to **AC** and
  click **Solve rail**.
- **SI demo board**: a six-layer KiCad project with good and bad versions of PCIe, USB and
  clock routing. Switch to **SI** and click **Scan**.
- **PCIe Gen 3 AC-coupled link**: a schematic channel. Press **F5** to simulate it and read
  the eye, TDR and COM.

The [tutorials](https://mohamoudali12.github.io/FaradEye/tutorials/index.html) walk through
each one.

## What it looks like

| DC: voltage drop and current | AC: PDN impedance |
|---|---|
| ![Voltage across the VCORE plane of the multiphase buck](https://raw.githubusercontent.com/MohamoudAli12/FaradEye/main/docs/source/images/dc-voltage.png) | ![Impedance at four probes against frequency, with the target line](https://raw.githubusercontent.com/MohamoudAli12/FaradEye/main/docs/source/images/ac-impedance.png) |
| **Coupled noise: switcher onto signals** | **SI: channels and eyes** |
| ![Noise at a victim's receiver against its ±800 mV margin](https://raw.githubusercontent.com/MohamoudAli12/FaradEye/main/docs/source/images/noise-waveforms.png) | ![A statistical eye diagram of a solved channel](https://raw.githubusercontent.com/MohamoudAli12/FaradEye/main/docs/source/images/si-eye.png) |

## Documentation

**<https://mohamoudali12.github.io/FaradEye/>**, also opened by **Help** (F1) in the app.

| Section | Read it to |
|---|---|
| [Tutorials](https://mohamoudali12.github.io/FaradEye/tutorials/index.html) | Learn FaradEye by running the examples, start to finish. |
| [How-to guides](https://mohamoudali12.github.io/FaradEye/how-to/index.html) | Get one job done on your own board: build a power tree, check decoupling, scan signal nets. |
| [Reference](https://mohamoudali12.github.io/FaradEye/reference/index.html) | Look something up: the windows, file types, shortcuts, terms. |
| [Explanation](https://mohamoudali12.github.io/FaradEye/explanation/index.html) | Understand the physics and how each solver turns copper into numbers, and what it leaves out. |

Every control in the app also explains itself in its tooltip.

## Contributing

Bug reports with a board snapshot are the most useful thing you can send: open an
[issue](https://github.com/MohamoudAli12/FaradEye/issues) and attach the `.faradeye.json.gz`
(**Save snapshot…**) and the setup `.yml`. For code, the
[development guide](https://mohamoudali12.github.io/FaradEye/development/index.html) covers the
checkout, tests, layout of the code and releases.

## License

FaradEye is free software under the
[GNU General Public License v3 or later](https://github.com/MohamoudAli12/FaradEye/blob/main/LICENSE).
FaradEye © 2026 Mohamoud Ali; KiPI, which it is built on, © 2026 Drew Maatman.

FaradEye meshes copper with Jonathan Shewchuk's
[Triangle](https://www.cs.cmu.edu/~quake/triangle.html), whose terms allow free use but
**not sale or inclusion in commercial products** without its author's licence; the author of
FaradEye likewise does not permit inclusion in commercial software. Using FaradEye for your
own design work is fine. See [License](https://mohamoudali12.github.io/FaradEye/development/license.html).
