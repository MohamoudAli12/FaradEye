(open-a-board)=
# Open a board and choose its nets

Every analysis starts the same way: get the board into a board window, check that FaradEye
sees the copper you expect, and tick the nets to analyse.

## Get the board in

**From KiCad (plugin).** Open the board in the PCB editor and click the **FaradEye** toolbar
button. FaradEye reads the board through KiCad's API. Keep **Refill zones** on (the toolbar
checkbox): it refills every zone before reading, so the copper FaradEye sees matches your
current routing. After editing in KiCad, click **Reload** ({kbd}`F5`).

**From a file (standalone).** On the start screen, click **Open board…**; in a board window,
**Open…** ({kbd}`Ctrl+O`), whose arrow lists recent boards. A file can also be dropped on
the command line: `faradeye my_board.kicad_pcb`.

FaradEye reads:

KiCad boards (`.kicad_pcb`)
: Zone fills come from the file as last saved. **Fill zones (B) and save in KiCad** before
  opening, or zones show as empty outlines.

ODB++ jobs (`.zip`, `.tgz`, an unpacked folder)
: From Altium, Allegro, PADS, Eagle and others. Export it *with its netlist*, or FaradEye
  cannot tell which copper belongs to which net.

HyperLynx (`.hyp`)
: Exported by most layout tools.

Altium Designer (`.PcbDoc`, `.PrjPcb`)
: Needs the {ref}`Altium reader <install>` (included from PyPI). Polygons are used as last poured, so
  repour all and save in Altium first.

FaradEye snapshots (`.faradeye.json.gz`)
: A board as FaradEye extracted it (copper, stackup, pads, vias, parts). Opens anywhere,
  without the design tool or its files: the way to share a board for a bug report or a
  review.

When a board file changes on disk, FaradEye offers to read it again, keeping the setup and
your ticked nets.

:::{tip}
A board's setup is found by name: `Board.kicad_pcb`, `Board.zip` and `Board.hyp` side by
side share `Board.faradeye-setup.yml`. So the same setup follows a design from KiCad to an
ODB++ export.
:::

## Check what FaradEye sees

Before setting anything up, compare the 3D view with your layout tool:

- **Copper layers** in the Board panel lists every layer with its thickness and height.
  Untick layers to look between planes.
- **Stackup** on the toolbar ({kbd}`Ctrl+L`) shows the layer stack to scale with each
  layer's material, thickness, εr and conductivity. Every analysis uses it. Untick **Lock
  to imported values** to try a different stackup without touching the design.

```{figure} /images/stackup.png
:alt: The Stackup window: a table of copper and dielectric layers and a to-scale cross-section

The Stackup window. Locked values come from the board; unlocking lets you edit them.
```

- **Display** sets the colouring (by layer or by net), the Z scale, and which of vias, pads,
  solder mask, silkscreen and part **3D Models** are drawn.

Missing copper almost always means unfilled zones, or an ODB++ job exported without its
netlist. See {doc}`troubleshooting`.

## Tick the nets

The **Nets** list in the Board panel decides what takes part. Only ticked nets are meshed and
solved, and only they appear in the setup's pin pickers.

- In the **power modes** (DC, AC, Noise), **Power & ground only** hides signal nets.
  **All power** ticks every power and ground net; **None** clears the list. Nets are tagged
  `[PWR]` or `[GND]` from their name, net class and zones.
- In **SI mode** the list switches to signal nets, grouped into differential pairs,
  single-ended nets and slow control nets, and keeps a set of ticks of its own.
- Several selected rows tick together: select them, then click one's box or press
  {kbd}`Space`. In SI mode, right-click two nets to make them a differential pair, or one to
  make it single-ended, when their names do not say so.

The ticks are saved with the setup.

:::{note}
Tick fewer nets for a faster first solve. A rail and its ground are enough for a DC check of
that rail.
:::

## Save a snapshot

**Save snapshot…** ({kbd}`Ctrl+S`) writes the board as FaradEye sees it to a
`.faradeye.json.gz`. Keep its setup `.yml` beside it and anyone can open both, with or
without KiCad.
