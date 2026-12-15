# Signal integrity on a real board

In this tutorial you check the signal nets of the **SI demo board**, a six-layer KiCad
project built to have a good and a bad version of each kind of link: PCIe, USB 3, USB 2,
DDR data and clocks. You will scan every net in one pass, find a broken return path, and
solve full channels to compare a good link with a bad one.

You need standalone FaradEye from a source checkout or the release zip, which include
`examples/si_demo`. (A PyPI install has no example boards; open
`examples/si_demo/si_demo.kicad_pcb` from a checkout instead.)

## 1. Open the board in SI mode

On the start screen, click **SI demo board**. When the board has loaded, click **SI** in the
toolbar ({kbd}`Ctrl+4`).

Three things change:

- The **Board** panel's net list now shows signal nets, in folding sections: **Differential
  pairs**, **Single-ended**, then slow control nets and ground and power. SI mode keeps its own
  ticks, separate from the power modes'.
- The setup panel becomes the **Signal Integrity setup**, with **Quick Scan**, **Channels**,
  **Settings** and **Solve** tabs, and a **Channel** picker at its top.
- The view tabs gain **SI plots**.

## 2. Scan every net

On the **Quick Scan** tab leave **Every signal net** selected and click **Scan**. FaradEye
cuts every trace into cross-sections a couple of millimetres apart and field-solves each one
with the copper around it. Sections that look the same are solved once, so this takes about
half a minute on this board.

```{figure} /images/si-scan.png
:alt: The Quick Scan table on the SI demo board: nets and pairs with PASS or FAIL, impedance ranges and lengths; the selected pair's findings below

The Quick Scan. Click a column header to sort; select a row to see its findings.
```

The table has a row per net or pair with its status, single-ended and differential impedance
ranges, length, worst crosstalk, unreferenced length, via stub and skew. Click **Status** to
bring the failures to the top.

Select **USB_D_P / USB_D_N**. Its impedance range is wide and the findings below say why:
part of its length has no reference plane under it. On this board that pair is routed across a
slot in the ground plane on purpose. The return current has to go around the slot, the
impedance jumps where the trace crosses it, and the 3D view colours that section of trace
well off target.

:::{tip}
Unreferenced length is the single most common SI layout bug, and the scan finds it on every
net in one pass. Run a scan on every board before tape-out.
:::

## 3. Solve a good channel

A scan checks the copper. A **channel** checks the link: driver, copper, vias, series parts
and receiver together, against what the interface needs.

This board already has channels. Pick **PCIe TX0 (good)** in the **Channel** box at the top of
the panel and open the **Solve** tab. Click **Solve** ({kbd}`Ctrl+Enter`).

FaradEye extracts the pair's cross-sections and vias, builds its S-parameters across the
sweep, finds the best equaliser settings for PCIe, and computes the eye and the waveforms.
The result appears as a list of checks:

```{figure} /images/si-3d.png
:alt: The SI demo board in 3D with the PCIe TX0 pair highlighted from TX U1 to RX J1, the checks table on the right all PASS

A solved channel: its traces coloured by impedance in 3D, with its TX and RX labelled, and every
check in the setup panel.
```

Every check passes: impedance within tolerance, insertion and return loss inside the PCIe
limits, low mode conversion, no skew, an open eye.

## 4. Read the plots

Open the **SI plots** tab and step through the **Show** box:

**Eye diagram**
: The statistical eye at the receiver after equalisation, with contours at several BERs
  and a bathtub curve beneath. The height and width are measured at the interface's BER.

```{figure} /images/si-eye.png
:alt: Statistical eye diagram of PCIe TX0 (good), wide open

The eye of the good PCIe channel.
```

**Impedance (TDR)**
: Impedance against time along the channel, with the target. Each via and the AC-coupling
  capacitors show as a bump or dip; the long flat run between them is the trace.

```{figure} /images/si-tdr.png
:alt: TDR of PCIe TX0: flat near 88 ohms with dips at the capacitor and vias

The TDR of the good channel.
```

**S-parameters**, **Waveforms at the dies** and **Pulse response** show the loss, what the
receiver's input actually sees, and how one bit spreads into its neighbours.

## 5. Compare a bad one

Pick **PCIe TX1 (bad)** and solve it. Look at which checks fail and find the cause in its
TDR. Then choose **Solved channels compared** in the Show box: every solved channel side by
side. The difference between the good and bad routing of the same interface is what to look
for on your own boards.

{doc}`/explanation/reading-si-results` shows good and bad examples of every plot from this
board, and explains what each feature means.

## What you learned

- SI mode has its own net list and ticks.
- **Quick Scan** checks every net's copper in one pass, with no setup.
- A **channel** checks a whole link against its interface, with eye, TDR and S-parameters.
- **Solved channels compared** puts runs side by side.

Next: {doc}`schematic-channel`. To do this on your own board, see
{doc}`/how-to/signal-nets`.
