# A channel from a schematic

The schematic editor answers a question that comes before the layout: *if I route this
link with these lines, vias and parts, will it work?* You draw the channel as a circuit
SI tool would — a driver, transmission lines, vias, series parts and a receiver — and
FaradEye lays it out as a small board and solves that board with the same engine it uses
for real layouts.

In this tutorial you simulate the built-in **PCIe Gen 3 AC-coupled link**, look at its eye,
then change its layout and compare the two runs.

:::{note}
The schematic editor is **experimental**: its file format and controls may still change.
:::

## 1. Open the example

On the start screen, click **PCIe Gen 3 AC-coupled link** under *Examples*. A schematic
window opens.

```{figure} /images/schematic-editor.png
:alt: The schematic editor with the PCIe example: a differential driver, coupled microstrip, AC-coupling capacitors, vias to a stripline, vias back and a receiver; a STACKUP block and an SI CHANNEL block above

The PCIe example. Parts are placed from the toolbar; the **STACKUP** and **SI CHANNEL**
blocks hold the board and the channel's settings.
```

Read the channel left to right: **TX1**, a differential driver; **CL1**, a coupled
microstrip on F.Cu; **C1/C2**, the 220 nF AC-coupling capacitors; **CL2**; vias **V1/V2**
down to In2.Cu; **CL3**, a 40 mm stripline; vias **V3/V4** back up; **CL4**; and **RX1**.
Every part's values are printed beside it.

Two blocks sit above the circuit:

- **STACKUP** is the board the channel is laid out on: its copper layers, which are planes,
  and the dielectrics between them.
- **SI CHANNEL** names the channel and its **interface**, here PCIe Gen 3 at 8 GT/s. The
  interface sets the data rate, the terminations, the equaliser and the limits the result is
  checked against.

Click a part to see its fields on the **Properties** tab at the right. The **Channels** tab
shows each channel as a card, and **Stackup** the layer table behind the block.

```{figure} /images/schematic-channels.png
:alt: The Channels tab: a card for the PCIe Gen 3 link with its interface, transmitter, receiver and equaliser

The Channels tab: one card per channel.
```

## 2. Simulate

Click **Simulate** at the top right, or press {kbd}`F5`. FaradEye checks the schematic, lays
it out as a board, extracts every line's cross-section and every via, and solves the
channel. The **Results** tab opens when it is done.

```{figure} /images/schematic-eye.png
:alt: The Results tab: a statistical eye diagram with its height and width marked, the BER contours and the bathtub curve below

The statistical eye at the receiver after equalisation, with BER contours and a bathtub
curve.
```

The line above the plot is the verdict: **WARN** here, because one section's impedance is
off its target, with the eye height and width, the skew, the insertion loss at Nyquist and
the delay. The eye itself is wide open: the channel would work, but one part of its routing
is not as clean as it could be.

Change **Show** to step through the other views:

- **Impedance (TDR)**: the impedance along the channel. Each line and via is a step;
  this is where the WARN comes from.
- **S-parameters**: insertion loss, return loss and, for a pair, mode conversion, against the
  interface's limits.
- **Waveforms at the dies** and **Pulse response**: what the receiver actually sees.

{doc}`/explanation/reading-si-results` explains each view and what good and bad look like.

```{figure} /images/schematic-tdr.png
:alt: The impedance profile of the PCIe example along its length

The TDR: impedance against distance. Vias show as dips.
```

## 3. Look at the layout

Open the **Layout** tab. FaradEye laid the schematic out as a board: each line as a track
of its length on its layer, each via as a barrel with its pad and anti-pad.

```{figure} /images/schematic-layout.png
:alt: The Layout tab: the PCIe link drawn as tracks from TX1 to RX1, with the layer toggles and the channel legs table

The layout the schematic made. The **Channel legs** table gives each leg's length, vias and
P–N skew.
```

**3D view** above the layout shows the same board in 3D, as a board window would.

```{figure} /images/schematic-layout-3d.png
:alt: The laid-out PCIe channel in 3D, showing the stripline on the inner layer and the vias

The laid-out board in 3D.
```

## 4. Change the layout and compare

The layout is editable. Drag a track's corner to move it; double-click a track to add a
corner. To lengthen one leg of the pair, double-click it twice and drag the piece between
the two new corners outward: a bump, as you would add to fix skew.

Now press {kbd}`F5` again. A second run is made from the edited layout, and the **Run**
box in the Results tab now lists both: *Run 1 (from schematic)* and *Run 2 (edited
layout)*. Pick one run and set **Compare with** to the other: the TDR, S-parameters,
waveforms and pulse draw the second run dashed under the first, so the effect of your
edit is the difference between the two curves.

:::{tip}
If you change the schematic after editing the layout, Simulate asks whether to **rebuild
the layout from the schematic** (your edits are lost) or **keep your layout** (the new
part values, drivers and receivers are used, but not the new geometry).
:::

## 5. Save

**File → Save** writes the schematic, with its layout edits and runs' settings, as a
`.faradeye-sch.json` file. **Save results…** on the results bar keeps the solved runs to
reopen later, and **Report…** writes an HTML or PDF report of the channel.

## What you learned

- A schematic channel is a circuit of lines, vias and parts plus two blocks: the stackup and
  the channel's interface.
- **Simulate** lays the schematic out and solves it with the board engine, so a drawn
  channel and a routed one are judged the same way.
- The layout can be edited and simulated again; **Compare with** overlays the runs.

To draw your own, see {doc}`/how-to/channel-schematic`.
