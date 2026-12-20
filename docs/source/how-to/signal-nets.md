(si-howto)=
# Check signal nets and high-speed channels

Signal Integrity mode ({kbd}`Ctrl+4`) works at two depths:

- **Quick Scan** looks at every signal net at once: impedance, crosstalk, return path, stubs
  and pair skew. It needs no setup, and is the right first pass on any board.
- A **channel** is one link solved in full, driver to receiver: S-parameters, TDR, eye,
  COM and waveforms, checked against its interface's limits.

Use the scan to find the nets worth a channel.

## Scan every net

On the **Quick Scan** tab, choose **Every signal net** (or only the nets ticked in the Board
panel) and click **Scan**. Each trace is cut into cross-sections every couple of millimetres
and each section is field-solved with the copper around it; sections that look alike are
solved once, on every CPU core.

```{figure} /images/si-scan.png
:alt: SI mode after a Quick Scan of the SI demo board: the scan table with PASS and FAIL per net, the selected net's findings below it

The Quick Scan: one row per net or pair, its findings below. The 3D view colours the
scanned traces by their impedance error.
```

Each row gives a net's (or pair's) **status**, its impedance range, length, worst
crosstalk, unreferenced length, longest via stub and pair skew. Select a row to see its
findings and where they are; in 3D, traces are coloured by how far their impedance is from
target.

What a FAIL usually means:

| Finding | Usual cause |
|---|---|
| Impedance out of range | Wrong width for the layer; a neck-down through a pin field; a reference plane missing under part of the route. |
| Unreferenced length | The trace crosses a split or a void in its reference plane: the return current has to detour. |
| Crosstalk | Another net runs too close for too long. |
| Stub | A through via used on an inner layer, leaving the rest of the barrel hanging. |
| Skew | The two legs of a pair differ in length. |

Targets come from the net names (USB 90 Ω, PCIe 85 Ω, otherwise 100 Ω differential and the
**Z0 target** single-ended); set them on the **Settings** tab. Slow control nets (resets,
enables, I²C, LEDs) are left out unless **Slow nets** is ticked.

## Make a channel

Tick the nets in the scan table that need a full solve (or select one) and click **Make a
channel**: each becomes a channel with its pair and its worst neighbour as an aggressor. Or
build channels on the **Channels** tab:

- **Add** one channel: its **Net** (and **Pair with** for a differential pair), **Through
  series parts** to follow it past series resistors and AC-coupling capacitors.
- **Add bus…** makes many at once, between a transmitter and a receiver part: a DDR byte
  lane, an ADC's data lines, SerDes lanes.

Then for each channel:

- **Interface** sets the data rate, swing, edges, terminations, modulation (NRZ, PAM3,
  PAM4), equaliser and the limits it is checked against: PCIe, USB, DDR, HDMI, Ethernet
  backplane and others, or **Custom**. Any value can be overridden; a field showing
  *interface's* uses the interface's.
- **Transmitter** and **Receiver** parts; FaradEye guesses them as the net's farthest
  parts, and **Swap** turns a bidirectional net round (a DDR read instead of a write).
- **Driver** and **Receiver buffers**: **Generic** (supply, output resistance, edge, pad
  capacitance) or an **IBIS model** from the part's `.ibs` file.
- **Equaliser**: TX FFE, RX CTLE and RX DFE stages, each on or off, tuned automatically for
  the most open eye or set by hand.
- **Jitter**: the transmitter's random (rms), deterministic (peak to peak) and duty-cycle
  distortion, and the receiver's random and deterministic, in UI. Left alone, the
  transmitter's are the interface's figures and the rest are none; 0 is a value of its own.
  Enter what the datasheet gives for the part, not a total measured at the end of a link:
  that includes ISI, which is already worked out from the channel.
- **Aggressors**: neighbouring nets whose crosstalk is solved with it.

## Solve and read

Pick a channel at the top of the panel (or tick several in **Channels**) and click **Solve**
on the **Solve** tab. The verdict is PASS, WARN or FAIL, with every check listed: impedance,
insertion and return loss, mode conversion, skew, eye, COM, overshoot and ringback,
crosstalk.

The **SI plots** tab beside the 3D view shows the channel. Its first box chooses the view:

::::{grid} 1 1 2 2
:gutter: 2

:::{grid-item}
```{figure} /images/si-eye.png
:alt: Statistical eye diagram of a solved channel with its contours

**Eye diagram**: the statistical eye at the target BER against the receiver's mask.
```
:::

:::{grid-item}
```{figure} /images/si-tdr.png
:alt: Impedance profile of a solved channel

**Impedance (TDR)**: impedance along the channel; every discontinuity shows as a step.
```
:::

:::{grid-item}
```{figure} /images/si-sparams.png
:alt: Insertion and return loss of a solved channel against frequency

**S-parameters**: insertion, return loss and mode conversion against the limits.
```
:::

:::{grid-item}
```{figure} /images/si-waves.png
:alt: Waveforms at the driver and receiver dies

**Waveforms at the dies**: overshoot, ringing and ringback at the receiver.
```
:::
::::

**Pulse response** and **Solved channels compared** are the other views.
{doc}`/explanation/reading-si-results` explains what good and bad look like in each.

## Share and reuse

- **Report** writes one channel's HTML or PDF report; **Report several…** one report of
  several solved channels.
- **Export Touchstone…** saves the channel's S-parameters (`.s2p`/`.s4p`, ports at the dies),
  and **Export SPICE…** a passive SPICE subcircuit fitted to them, to run with your own
  buffers in any SPICE.
- **Save results…** keeps every solved channel and the scan; **Open results…** brings them
  back.

To try a routing idea before it is on a board, draw it in the
{doc}`schematic editor <channel-schematic>`.
