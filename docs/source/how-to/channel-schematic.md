(schematic-howto)=
# Draw and simulate a channel before layout

The schematic editor is for the questions that come before routing: *how much loss does
40 mm of stripline add? do these vias need back-drilling? which AC-coupling capacitor
footprint is cleaner?* You draw the channel from parts, FaradEye lays it out as a board and
solves it with the board engine, so the answer is the same one a routed board would get.

{doc}`/tutorials/schematic-channel` walks through the built-in example; this page is for
drawing your own. The editor is **experimental**.

## 1. Start a schematic

On the start screen, click **New schematic**, or in a schematic window **File → New
window**. **File → Open example** opens the PCIe example as a starting point to edit.

A new schematic has two blocks already: **STACKUP** and, once you add one, an **SI
CHANNEL**. Double-click either to edit it.

## 2. Set the stackup first

Line impedances depend on the stackup, so set it before choosing widths. On the **Stackup**
tab, set the number of **copper layers** (**Reset to a default stack of that many** gives a
sensible start), then each copper layer's thickness and role (**signal** or **plane**) and
each dielectric's thickness, εr and loss tangent. Click **Apply stackup**.

A line on an outer layer is a microstrip; on an inner layer between two planes, a stripline.
Plane layers are solid ground.

## 3. Place and wire the parts

Pick a part from the toolbar (or its key), click to place it, and press {kbd}`Space` to turn
it while placing. {kbd}`Esc` ends the tool.

| Part | Key | What it is |
|---|---|---|
| Select | {kbd}`S` | Select and move |
| Driver (Tx) | {kbd}`T` | The transmitter: single-ended or differential |
| Receiver (Rx) | {kbd}`E` | The receiver |
| Line | {kbd}`M` | A single transmission line on a layer, with width and length |
| Coupled | {kbd}`K` | A coupled pair (two lines and their spacing) |
| Via | {kbd}`V` | A layer change: from and to layers, drill, pad, stub |
| R, C, L | {kbd}`R` {kbd}`C` {kbd}`L` | Series parts |
| R⏚, C⏚, L⏚ | {kbd}`Shift+R` {kbd}`Shift+C` {kbd}`Shift+L` | Parts to ground: terminations, pull-downs |
| Wire | {kbd}`W` | An ideal connection: click a pin, click corners, click a pin to finish |

Wires are ideal; only lines, vias and parts have geometry. Select a part to edit its values on
the **Properties** tab; **Calculate impedance** there shows a line's Z0 (or Zdiff) on the
current stackup, so you can set its width to hit a target.

## 4. Add the channel

Press {kbd}`H` (or **Edit → Add SI channel**) to add an **SI CHANNEL** block, and set it on the
**Channels** tab: its **interface** (which sets the rate, modulation, terminations, equaliser
and the limits), the transmitter and receiver, the buffers and the equaliser. These are the
same fields as a board channel's; see {ref}`si-howto`.

## 5. Check, simulate, compare

- **Simulate → Check and lay out** ({kbd}`Ctrl+K`) checks the schematic and lays it out
  without solving: a quick way to find an unconnected pin.
- **Simulate** ({kbd}`F5`) solves. Each simulation is a **run**; the Results tab's **Run** box
  picks one and **Compare with** overlays another.
- The **Settings** tab sets the solver's section length, copper roughness, etch, via
  modelling and sweep range, as on a board.

Change one thing at a time and simulate again: the run comparison then shows exactly what that
change did.

## 6. Edit the layout

The **Layout** tab shows the board the schematic made. Drag corners, tracks, vias or parts;
double-click a track to add a corner; **Route** draws new track. Edits are kept with the
schematic and used by the next simulation. **Layout → Rebuild from schematic** throws them
away and lays out again.

## Moving around

The wheel zooms, a right- or middle-button drag pans, a right click opens a menu, and
{kbd}`Ctrl+0` (or **Fit**) fits the sheet. {kbd}`Ctrl+Z` undoes; {kbd}`Ctrl+C`, {kbd}`Ctrl+X`,
{kbd}`Ctrl+V` copy, cut and paste parts with the wires between them; {kbd}`Ctrl+D` duplicates.
The status bar always shows the current tool's hint.

Save with {kbd}`Ctrl+S` as a `.faradeye-sch.json` file.
