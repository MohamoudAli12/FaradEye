# How-to guides

Each guide gets one job done on your own board. They assume you know your way around the
window; if not, do the {doc}`tutorials </tutorials/index>` first.

## Getting set up

- {doc}`install` — as a KiCad plugin, from PyPI, or from the release zip; PARDISO and
  Altium support.
- {doc}`open-a-board` — get a board in, check the copper and stackup, tick the nets.

## Power integrity

- {doc}`power-tree` — describe regulators, loads and series parts, by Auto-fill, import or
  by hand. DC, AC and Coupled Noise all need it.
- {doc}`dc-drop` — voltage drop, current density, via current and temperature.
- {doc}`decoupling` — PDN impedance at a chip against its target.
- {doc}`switcher-noise` — switching noise coupled onto signal nets.

## Signal integrity

- {doc}`signal-nets` — scan every net, then solve channels in full.
- {doc}`channel-schematic` — draw a channel and simulate it before there is a layout.

## Afterwards

- {doc}`share-results` — reports, results files, snapshots, and data for other tools.
- {doc}`troubleshooting` — when something does not work.

```{toctree}
:hidden:

install
open-a-board
power-tree
dc-drop
decoupling
switcher-noise
signal-nets
channel-schematic
share-results
troubleshooting
```
