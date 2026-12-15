---
html_theme.sidebar_secondary.remove: true
---

# FaradEye

```{image} _static/logo/faradeye_logo_name_on_light.svg
:alt: FaradEye — Power & Signal Integrity
:height: 150px
:align: center
:class: only-light
```

```{image} _static/logo/faradeye_logo_name_on_dark.svg
:alt: FaradEye — Power & Signal Integrity
:height: 150px
:align: center
:class: only-dark
```

**FaradEye** field-solves a printed circuit board from its layout: the voltage drop and heat
in its copper, the impedance of its power distribution network, the switching noise a
regulator couples onto signal traces, and the impedance, loss, crosstalk and eye of its
signal nets. It runs as a KiCad 9/10 plugin or on its own with KiCad, ODB++, HyperLynx and
Altium board files, and has a schematic editor for sketching a channel before there is a
layout.

:::{admonition} Status
:class: note
Version {{ release }} is an **alpha**. Treat results as an engineering estimate and
sanity-check anything surprising.
:::

```{image} images/hero-current-density.png
:alt: The board window in DC mode, current density with flow lines on the multiphase buck example
:class: hero-shot
```

## How these docs are organised

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} {octicon}`mortar-board` Tutorials
:link: tutorials/index
:link-type: doc

**Learn by doing.** Open an example, solve it, and read what comes back. Start here if
FaradEye is new to you.
:::

:::{grid-item-card} {octicon}`tools` How-to guides
:link: how-to/index
:link-type: doc

**Get a job done on your own board.** Install, build a power tree, check decoupling, find
noisy traces, scan signal nets, share results.
:::

:::{grid-item-card} {octicon}`book` Reference
:link: reference/index
:link-type: doc

**Look it up.** The board and schematic windows, part fields, files, shortcuts and terms.
:::

:::{grid-item-card} {octicon}`light-bulb` Explanation
:link: explanation/index
:link-type: doc

**Understand it.** The physics behind each analysis, how the solvers work, how to read an
eye or a TDR, and what FaradEye leaves out.
:::
::::

## The four analyses

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} DC — voltage drop and heat
:link: how-to/dc-drop
:link-type: doc
:img-top: images/dc-voltage.png

Does every load get its voltage? Which copper and vias carry too much current, and how hot
do they get?
:::

:::{grid-item-card} AC — PDN impedance
:link: how-to/decoupling
:link-type: doc
:img-top: images/ac-impedance.png

How stiff is the supply a chip sees, from kHz to hundreds of MHz, against its target?
:::

:::{grid-item-card} Coupled Noise
:link: how-to/switcher-noise
:link-type: doc
:img-top: images/noise-waveforms.png

How much of a switcher's noise reaches a signal net, by which path, within its margin?
:::

:::{grid-item-card} Signal Integrity
:link: how-to/signal-nets
:link-type: doc
:img-top: images/si-eye.png

Impedance, return path and crosstalk on every net; S-parameters, TDR, eye and COM per
channel.
:::
::::

## Getting help

- Every control has a tooltip; it is the most precise description of what a field does.
  {kbd}`F1` opens these docs.
- Something not working? See {doc}`how-to/troubleshooting`.
- Found a bug? Open an [issue](https://github.com/MohamoudAli12/FaradEye/issues) with a
  board snapshot and its setup file.

```{toctree}
:hidden:
:maxdepth: 2

tutorials/index
how-to/index
reference/index
explanation/index
development/index
```
