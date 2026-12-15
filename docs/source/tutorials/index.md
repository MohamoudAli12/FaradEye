# Tutorials

Each tutorial opens one of the examples that ship with FaradEye and takes it from an empty
window to a result you can read. Nothing needs to be set up first: the examples carry their
own setup. Do them in order if FaradEye is new to you; each one introduces the parts of the
window the next one takes for granted.

::::{grid} 1 1 3 3
:gutter: 3

:::{grid-item-card} 1. Power integrity on a core rail
:link: power-integrity
:link-type: doc

The multiphase buck: DC voltage drop, current density and temperature, then the PDN
impedance at the load. About 15 minutes.
:::

:::{grid-item-card} 2. Signal integrity on a real board
:link: signal-integrity
:link-type: doc

The SI demo KiCad project: scan every signal net, turn a suspect into a channel, solve its
eye. About 15 minutes.
:::

:::{grid-item-card} 3. A channel from a schematic
:link: schematic-channel
:link-type: doc

The PCIe Gen 3 example: simulate a drawn channel, lay it out, change the layout and compare
the runs. About 10 minutes.
:::
::::

The tutorials use standalone FaradEye, whose start screen opens the examples in one click.
In the KiCad plugin, open the same files with **Open snapshot…**; they are in the
`examples/` folder of a [source checkout or release
zip](https://github.com/MohamoudAli12/FaradEye/releases/latest).

```{toctree}
:hidden:

power-integrity
signal-integrity
schematic-channel
```
