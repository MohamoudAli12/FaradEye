# Power integrity on a core rail

In this tutorial you solve the **multiphase buck** example: a 12 V input, a four-phase buck
converter and a 0.9 V, 40 A core rail feeding one large BGA. You will see whether the BGA
gets its voltage, where the current crowds, how hot the copper gets, and whether the
decoupling holds the rail's impedance under its target.

Everything is already set up in the example, so you will only open, solve and read. The
{doc}`how-to guides </how-to/index>` show how to build the same setup on your own board.

## 1. Open the example

Start FaradEye. The start screen has a **Schematic** card, a **Board** card, your recent
files and, along the bottom, **Examples**. Click **Multiphase buck**.

```{figure} /images/start-screen.png
:alt: The start screen in dark mode: Schematic and Board cards, recent lists and three examples

The start screen. It stays open behind your windows; **Start screen** at the right of a
board window's toolbar brings it back.
```

A board window opens and reads the board. Its layout is the same in every analysis:

```{figure} /images/board-window.png
:alt: The board window with the multiphase buck loaded: Board panel left, 3D view centre, PI setup right, Log below

The board window: **Board** panel (left), the views (centre), the mode's setup (right) and the
**Log** (bottom).
```

- The **toolbar** starts with the analysis mode: **DC**, **AC** and **Noise** under *Power
  Integrity*, **SI** under *Signal Integrity*. DC is selected.
- The **Board** panel lists the nets. Only ticked nets take part in an analysis; here
  VCORE, VIN and GND are ticked.
- The **3D view** shows the copper. Drag to rotate, scroll to zoom, middle-drag to pan.
- The **PI setup** on the right holds the power tree, tab by tab, and ends in a **Solve** tab.
- The **Log** streams every stage of every task.

Each panel's arrow button folds it to a thin rail, and **Focus** ({kbd}`Ctrl+Shift+F`)
folds all three so the view fills the window.

## 2. Look at the power tree

Click the **Power tree** tab above the 3D view.

```{figure} /images/power-tree.png
:alt: The power tree: source J1 at 12 V feeding VIN, a 4-phase SMPS U1 making 0.9 V VCORE, load U10 at 40 A and three capacitor banks

The power tree draws the setup left to right in the direction power flows.
```

Read it left to right: **J1**, an ideal 12 V source, feeds the **VIN** rail; **U1**, a
four-phase switcher at 90 % efficiency, takes its input from VIN and makes **VCORE** at
0.9 V; **U10** draws 40 A from VCORE with a ±3 % tolerance. The purple boxes are the
capacitor banks the AC analysis will use.

This is the model FaradEye solves. Back in the **PI setup**, the **VRMs**, **Loads** and
**Series links** tabs hold the same entries as forms. Click **U1** on the VRMs tab and
scroll: its output is the four inductors, its input the high-side FETs, and its **Sense
pins** are on U10. U1 regulates the voltage *at the BGA*, not at its own output, which
matters in a moment.

## 3. Solve DC

Open the **Solve** tab of the PI setup and click **Solve all** (or press
{kbd}`Ctrl+Enter`). The example has its thermal model on, so the button reads *Solve all
(electro-thermal)*: copper losses heat the board, and the warmer copper's higher resistance
is fed back until the two agree.

The Log shows each stage: meshing each net group, solving the tree from the load back to
the source, then the thermal passes. When it finishes, the 3D view shows the result.

## 4. Read the DC result

Under **Results**, the first box picks the net group and the second the field painted on the
copper. Choose **VCORE** and **Voltage**.

```{figure} /images/dc-voltage.png
:alt: Voltage over the VCORE plane, from the four inductors on the left to the BGA on the right

Voltage on VCORE. The colour scale is set by the result; **Color scale** narrows it.
```

The copper is highest near the BGA and lowest near the inductors. That is remote sense at
work: U1 raises its output until the sense pin on U10 reads 0.9 V, so the copper upstream of
the load sits *above* 0.9 V. FaradEye calls a pin above the regulated voltage a **boost** and
below it a **drop**; a load is judged by its worst pin either way.

The **Loads** table under it gives the verdict: U10's mean, lowest and highest pin, in mV from
the target (the drop-down at the right of the tabs changes the unit), and **PASS** because
every pin is inside ±3 %.

Now choose **Current density** and tick **Arrows**.

```{figure} /images/hero-current-density.png
:alt: Current density on VCORE with white flow arrows converging on the BGA's ball field

Current density with flow arrows. Bright copper carries the most current per square
millimetre.
```

The current leaves the four inductors, spreads over the plane and converges on the ball
field. The brightest copper is at the inductor pads and in the gaps between the BGA's balls,
where the current has the least room. On your own board, this is the view that finds
neck-downs and thermal reliefs choking a rail.

Choose **Via current** to see every via coloured by its current; the **Vias** results tab
lists them, and any over the via limit fail. Then choose **Temperature**.

```{figure} /images/dc-temperature.png
:alt: Board temperature from the electro-thermal solve, hottest under the BGA

The board temperature from the electro-thermal solve.
```

The copper is hottest where the current density was highest. The **Thermal** results tab
gives the hottest point of each layer against its limit.

:::{tip}
Click anywhere on the copper to probe it: the value appears in the **Info** box of the Board
panel. **Show copper** returns to the plain view; **Export ▾** saves the tables as CSV, the
3D result for ParaView, or the whole solve to reopen later.
:::

## 5. Solve AC

Switch to **AC** with the toolbar or {kbd}`Ctrl+2`. The setup panel becomes the **AC setup**,
sharing the VRMs and series links with DC and adding **Capacitors**, **Probes**,
**Packages** and **Sweep**. Open **Probes**: one probe sits on U10's VCORE and GND pins,
with a target impedance.

On the **Solve** tab, choose **U1: VCORE** as the **Rail** and click **Solve rail**. FaradEye
meshes the rail and its ground, solves the copper at a set of frequencies with every
capacitor model mounted on its pads, and sweeps the result across frequency. On a large rail
this takes a minute or two; the Log counts the field solves.

## 6. Read the impedance

The **Impedance** tab opens with |Z| at the probe against frequency.

```{figure} /images/ac-impedance.png
:alt: Impedance of VCORE at U10 against frequency, with the dashed target line and the VRM bandwidth marker

|Z| at U10 (solid) against its target (dashed). The target applies above the VRM's control
loop bandwidth (dotted).
```

Read it from left to right:

- **Below about 100 kHz** the curve rises toward low frequency. The regulator is left out of
  the AC model (the *open-loop* impedance), and below its control loop bandwidth the loop,
  not the copper, holds the rail. The target is only judged above that line.
- **The valleys** are where capacitor banks resonate with their mounting inductance; the peak
  between them is an **anti-resonance**, where one bank's inductance meets the next one's
  capacitance.
- **Above a few tens of MHz** the curve climbs with the inductance of the capacitors' pads,
  vias and the plane to the BGA, and crosses the target. The **Results** table marks the
  probe **FAIL** with the worst point.

That is a realistic finding: the bulk capacitance is fine, but nothing close enough to the
BGA holds the rail at the highest frequencies. Click the curve to place a cursor and read
values; drag along it, or use the arrow keys.

The **Board map** tab shows where each capacitor and probe sits on the mesh, so you can see
how far the small capacitors are from the load.

```{figure} /images/ac-board-map.png
:alt: Board map of VCORE and GND with the mesh, capacitor positions and the probe

The board map: the rail and ground copper as meshed, with every capacitor and probe.
```

## What you learned

- A board window has the same four areas in every mode; the mode switch changes the setup
  panel and the views.
- The **power tree** (VRMs, loads, series links) is set up once and shared by DC, AC and
  Coupled Noise.
- **DC** results are fields on the copper plus tables with PASS/FAIL per load, VRM, via and
  layer. Remote sense makes the copper near the regulator sit *above* its set voltage.
- **AC** results are |Z| at each probe against a target, judged above the regulator's
  bandwidth.

Next: {doc}`signal-integrity`. To do this on your own board, start with
{doc}`/how-to/open-a-board` and {doc}`/how-to/power-tree`.
