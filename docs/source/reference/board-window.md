(board-window)=
# The board window

One board window shows one board. It has the same four areas in every analysis mode; the
mode decides what the setup panel and the view tabs hold.

```{figure} /images/board-window.png
:alt: The board window: toolbar, Board panel on the left, views in the centre, the setup panel on the right and the Log at the bottom

The board window in DC mode.
```

## Toolbar

Left to right, in groups:

Analysis mode
: **DC**, **AC** and **Noise** under *Power Integrity*; **SI** under *Signal Integrity*
  ({kbd}`Ctrl+1`–{kbd}`Ctrl+4`). The mode's colour (green for power, violet for SI) carries
  into the panel badges. Switching keeps every mode's setup and results.

The board
: **Open…** (standalone; its arrow lists recent boards) or **Open snapshot…** (plugin),
  **Reload**, **Refill zones** (plugin), **Save snapshot…** and **Open results…**.

The camera
: **Top**, **Bottom**, **Iso** and **Screenshot…**, as icons.

**Stackup**
: The layer stack window (below).

At the far right
: **Start screen** (standalone), **Help**, **About**, and the light/dark switch.

Every button's tooltip names its shortcut; see {doc}`shortcuts`.

## Board panel (left)

What is on the board and what is shown of it.

- **Nets**: tick the nets that take part. The power modes list power and ground nets
  (**Power & ground only**, **All power**, **None**); SI mode lists signal nets in folding
  sections — differential pairs, single-ended, slow control, ground and power — with its own
  ticks. A filter box narrows either list.
- **Copper layers**: each layer's thickness and height, ticked to show.
- **Display**: colour by layer or by net, **Z scale** (stretches the board's thickness to see
  between layers), layer opacity, and which of vias, pads, mask, silkscreen, part **3D
  Models** and **PI Models** (markers on the parts of the current setup) are drawn. **Dim
  other nets** and **Hide non-simulated copper** keep the eye on the ticked nets.
- **Info**: whatever you last clicked in 3D. In the plugin, **Select** selects it in KiCad's
  PCB editor.

## Views (centre)

Tabs above the view; which appear depends on the mode.

| Tab | Mode | Shows |
|---|---|---|
| 3D view | all | The board, and results painted on its copper |
| Power tree | power modes | The power tree as a block diagram ({kbd}`Ctrl+T`) |
| Impedance | AC | \|Z\| per probe against frequency, with targets and a cursor |
| Board map | AC | The meshed rail and ground with capacitors and probes |
| Transient | AC | Estimated droop and overshoot after a load step |
| Waveforms | Noise | Converter waveforms and victim noise, in time or frequency |
| SI plots | SI | Eye, TDR, S-parameters, waveforms, pulse response, channel comparison |

In 3D: drag to rotate, scroll to zoom, middle-drag or shift-drag to pan, click to probe.
**Focus** at the right of the tabs ({kbd}`Ctrl+Shift+F`) folds the side panels and the log
away so the view fills the window, and **Restore** brings them back.

## Setup panel (right)

The current mode's setup: **PI setup**, **AC setup**, **Coupled Noise setup** or **Signal
Integrity setup**. Each has:

- the **setup bar**: the setup file's name, an *unsaved* marker, **Import…** and
  **Auto-fill** (power modes) and **Save**. All modes share one setup file;
- tabs for what to model, each list with **Add**, **Duplicate** and **Remove**;
- a final **Solve** tab: what to solve, anything stopping the solve (in red), the solve
  button, **Report**, and the results.

Fields in bold are needed to solve; grey ones are optional; grey italic ones are used by
another mode only. Every field has a tooltip.

## Log (bottom)

Every task streams its stages here, with a progress bar and **Cancel** ({kbd}`Esc`). Folded,
the log is one line with its last message and the progress.

## Folding panels

Each panel's arrow button folds it: a side panel becomes a thin rail with its badges, the log
a single line. Its open button brings it back. Each panel stays folded or open from one
start to the next.

## Stackup window

**Stackup** ({kbd}`Ctrl+L`) lists every copper and dielectric layer with its material,
thickness, εr, thermal conductivity and resistivity, beside a to-scale cross-section.
Below are the board-wide copper resistivity and temperature coefficient, and the dielectric
loss tangent and default εr for AC and SI.

Values come from the board and are locked. Untick **Lock to imported values** to try other
thicknesses or materials; every analysis then uses the edited stackup, and **Reset** returns
to the board's.

## Plugin and standalone differences

| | Plugin | Standalone |
|---|---|---|
| Board comes from | The PCB editor, through the KiCad API | A file |
| Opening others | **Open snapshot…** | **Open…**, start screen |
| Re-reading | **Reload**, with **Refill zones** | **Reload**; also offered when the file changes |
| Start screen | none | **Start screen** button |
| Select in KiCad | yes | no |
