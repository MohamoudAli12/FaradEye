(ac-howto)=
# Check decoupling against a target impedance

**Goal:** see the impedance a chip's supply pins look into, from kHz to hundreds of MHz, and
whether the capacitors and copper hold it under the chip's target. AC mode
({kbd}`Ctrl+2`) shares the {doc}`power tree <power-tree>` with DC and adds capacitor
models, probes and a sweep.

## 1. Give the capacitors models

Open the **Capacitors** tab. A **model** is a capacitance, ESL and ESR shared by identical
parts; tick parts in the table to give them the model.

- **Models from values** makes one model per distinct value among the capacitors that have
  none, reading the capacitance (and voltage rating and dielectric, if the value says, as in
  `10uF 6.3V X5R`). Enter ESL and ESR from the datasheet.
- **Import SPICE model…** uses the manufacturer's model instead, at every frequency.
- **Tick same value / footprint** selects identical parts at once. A 0402 and an 0603 of the
  same value differ in ESL: give them separate models.

Enter the part's own ESL. The mounting (pads, vias, the plane spreading to the pins) is not
an input: FaradEye solves it from the copper. That is most of what this analysis is for.

:::{tip}
A ceramic's nominal capacitance is not what it delivers. Give class II parts their **voltage
rating** and **dielectric**, then tick the deratings on the **Sweep** tab (DC bias, aging,
tolerance, temperature) to simulate the capacitance actually left.
:::

## 2. Place probes and set targets

Open **Probes** and add one where the impedance matters: a chip's supply and ground pins.
**From DC load** copies a DC load's pins. A rail may have several probes; they are solved
together.

Give each probe a **target**, flat up to a frequency or a custom piecewise line. If the
datasheet gives no target, the **Target Impedance/Frequency Calculator…** derives one from
the rail's voltage, its AC tolerance, and the chip's load step and slew rate. With a load
step set, the solve also estimates the rail's transient droop and overshoot at the probe.

Each VRM needs its **control loop bandwidth**: the regulator is left out of the AC model, so
below that frequency the result is not the rail's real impedance, and targets are only judged
above it. {doc}`/explanation/ac` explains why.

:::{note}
If the chip vendor provides a package model (an N-port Touchstone file), add it on the
**Packages** tab and probe the **die** instead of the balls: the target then applies where
the silicon actually sees it.
:::

## 3. Solve the rail

On the **Solve** tab pick the **Rail** (by its VRM) and **Ground**, and click **Solve rail**.
FaradEye meshes the rail and ground copper, solves the fields at a set of frequencies with
every capacitor mounted, and sweeps the result. The **Sweep** tab sets the range and
density; the **Mesh** tab how finely the copper is resolved.

## 4. Read the curve

```{figure} /images/ac-impedance.png
:alt: Impedance of VCORE at U10 against frequency: a low-frequency rise, two resonance valleys, an anti-resonance peak and a high-frequency climb crossing the dashed target

|Z| at the probe (solid) and its target (dashed), judged above the VRM bandwidth (dotted).
```

Read it in bands:

| Where | What sets it | If it is over the target |
|---|---|---|
| Below the VRM bandwidth | The regulator (not modelled) | Ignore; the loop holds the rail here. |
| Up to ~1 MHz | Bulk capacitance | More or larger bulk capacitors. |
| Valleys and peaks, 1–50 MHz | Each bank's resonance; **anti-resonance** peaks between banks | Add an intermediate value, or a part with more ESR to damp the peak. |
| Above ~50 MHz | Mounting and plane inductance to the pins | Move small capacitors next to the pins, shorten their vias, use a thinner dielectric to the ground plane. More capacitors far away do little. |

Click a curve to place a cursor and read |Z|; the **Results** table gives each probe's
worst point and PASS/FAIL. The **Board map** tab shows the meshed copper with every
capacitor and probe, to see how far the small parts are from the pins.

```{figure} /images/ac-board-map.png
:alt: Board map: meshed VCORE and GND copper with the capacitor positions and the probe

The board map. Distance from capacitor to probe is inductance.
```

The **Transient** tab shows the estimated droop and overshoot after a load step, for probes
with a load step and slew rate.

## 5. Iterate

Change capacitor models or ticks and solve again. While iterating, a coarser mesh and fewer
field solves per decade (Mesh and Sweep tabs) make each run quicker; return to the defaults
for the final answer. **Save results…** keeps every
solved rail; **Report** writes the rail's HTML or PDF report.
