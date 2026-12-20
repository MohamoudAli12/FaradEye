(schematic-window)=
# The schematic window

A schematic window holds one channel drawing (or several channels sharing a
stackup), the board laid out from it, and the results of every simulation run.

```{figure} /images/schematic-editor.png
:alt: The schematic window: menu and part toolbar on top, the sheet in the centre, the Setup tabs on the right, the Log below

The schematic window with the PCIe example.
```

## Menus

**File**
: New window, Open example, Open…, Save, Save as…, Start screen, Close window.

**Edit**
: Undo and redo, delete, rotate, duplicate, copy, cut and paste (parts with the wires between
  them), Add SI channel, Stackup…, Fit view.

**Layout**
: Show the layout; Rebuild from schematic (discarding layout edits).

**Simulate**
: Check and lay out ({kbd}`Ctrl+K`); Simulate ({kbd}`F5`).

**Results**
: Write report…, Export Touchstone…, Export SPICE model…, Save results…, for the shown run.

## Toolbar

The part tools (each with a key; see {ref}`schematic-howto`), **Wire**, **Channel** and
**Fit**, then the green **Simulate** button.

## Views (centre)

**Schematic**
: The sheet. The **STACKUP** block draws the layer stack; each **SI CHANNEL** block names a
  channel and its interface. Double-click either to edit it.

**Layout**
: The board laid out from the schematic, editable: **Select** and **Route** tools, the
  layer and width for new track, layer visibility, **3D view**, **Fit**, and **Rebuild from
  schematic**. The **Channel legs** table lists each leg's length, via count and P–N skew.

**Results**
: The results bar (**Run**, **Channel**, **Compare with**, **Report…**, **Touchstone…**,
  **SPICE…**, **Save results…**), the verdict line, and the SI plots with a **Show** box,
  as in a board window's SI plots.

## Setup tabs (right)

| Tab | Holds |
|---|---|
| Properties | The selected part's values; for a Tx or Rx, its buffer (generic or an IBIS model); for a line, **Calculate impedance** |
| Channels | One card per channel: interface, ends, TDR reference, equaliser, jitter |
| Stackup | Copper layers (thickness, signal or plane) and dielectrics (thickness, εr, tan δ); **Apply stackup** |
| Settings | Section length, neighbour window, etch, copper roughness, via modelling, sweep range, TDR span |

## Runs

Every **Simulate** is a run, labelled *Run N (from schematic)* or *Run N (edited layout)*.
The results bar picks a run and a channel to show, and **Compare with** draws another run of
the same channel dashed beneath it in the TDR, S-parameters, waveforms and pulse views.

## Saved file

`.faradeye-sch.json`: the parts, wires, blocks, channels, settings and any layout edits. Open
it from the start screen, from **File → Open…**, or on the command line
(`faradeye link.faradeye-sch.json`).
