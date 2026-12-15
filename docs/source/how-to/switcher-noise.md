(noise-howto)=
# Find switcher noise on signal nets

**Goal:** find out how much of a buck or boost converter's switching noise reaches a signal
net, by which path, and whether it stays inside the receiver's noise margin. Coupled Noise
mode ({kbd}`Ctrl+3`) uses the switcher from your {doc}`power tree <power-tree>` as the
**aggressor** and the signal nets you choose as **victims**.

## 1. Describe the aggressor

On the **Aggressors** tab, click **Add** and pick a switcher VRM. FaradEye fills its
phases from the board: the inductor, the switch node, the switching device's input and
ground pins, and the capacitors on each rail.

Then enter what the board cannot tell it:

- **Switching frequency** (or set it once with a `PI_FSW` part field), and the switch node's
  **rise** and **fall times**. The edges matter more than anything else: noise above a few
  MHz scales with how fast they are.
- Optionally the device's **Coss**, **Rds(on)** and **Qrr** from its datasheet, for a more
  faithful ringing; without them typical values are used and the notes say so.
- The inductor's **winding axis** and whether it is **shielded**, for its stray field.

## 2. Choose the victims

On the **Victims** tab, **Add** a signal net. For each, set its **type** (CMOS push-pull,
open drain, terminated, LVDS leg, analog input, or undriven) and **logic level**. They decide
how strongly the line is held and its **noise margin**, which is what the noise is judged
against. Driver and receiver pins are guessed as the net's two farthest pads; set them if the
guess is wrong.

Not sure which nets are at risk? Skip this step and use **Scan nearby nets** when solving.

## 3. Solve

On the **Solve** tab, pick the **Aggressor** and the **Victims** to solve, and click
**Solve**. Tick **Scan nearby nets** to also rank every signal net with a trace within the
**Scan radius** of the converter; the worst are solved in full.

FaradEye builds the converter's waveforms from its operating point, traces each hot loop
through the copper, extracts the coupling to each victim segment by segment, and solves each
victim as a line at every harmonic.

## 4. Read the results

The table lists each victim's **peak noise**, its **margin**, the share of the margin used,
the dominant **mechanism** and PASS/FAIL.

```{figure} /images/noise-waveforms.png
:alt: Waveforms tab: the noise at a victim's receiver over two switching periods, with spikes at each edge, against the ±800 mV margin lines

Noise at the victim's receiver against its margin. Each mechanism can be shown on its own.
```

The **Waveforms** tab shows the noise over time at the receiver (and driver), split by
mechanism; **Spectrum** shows it over frequency, and **20 MHz limit** shows what a
bandwidth-limited scope would measure. Choosing other plots in its first box shows the
switch node, inductor current, capacitor currents and rail ripple.

In the 3D view, three selectors show *where* it happens:

- **Coupling in 3D** colours each piece of the victim's trace by its share of the peak noise,
  for all mechanisms together or one at a time.
- **Hot loops in 3D** draws each capacitor's ripple current loop through the copper: the
  source of inductive coupling.
- **Fields in 3D** shows the magnetic or electric field on a slice at a set height above the
  board, optionally animated over a period.

```{figure} /images/noise-hot-loops.png
:alt: The coupled-noise example in 3D with each capacitor's hot loop drawn as streamlines through the copper

Hot loops in 3D: each capacitor's ripple current traced through the copper, the source of
inductive coupling.
```

## 5. Fix by mechanism

| Dominant mechanism | Means | Usual fix |
|---|---|---|
| Capacitive | The victim runs beside the switch node | Move it away, or onto a layer shielded by a plane; keep switch-node copper small; slow the edges. |
| Inductive | The victim's loop links a hot loop's field | Put input capacitors right at the switching device over a solid ground plane; route victims on the far side of that plane. |
| Common ground | The switcher's return current flows between the victim's driver and receiver | Keep the switching return away from the victim's ends; add ground copper and vias between them. |

Weak drivers (open drain, high impedance) fail where push-pull lines pass: a stronger
pull-up, termination or a filter at the receiver helps there. {doc}`/explanation/noise`
explains the model and what it leaves out.
