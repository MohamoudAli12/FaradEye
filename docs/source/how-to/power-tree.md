(power-tree-howto)=
# Build a power tree

The **power tree** says where power enters the board, which regulators turn one rail into
another, which parts draw current, and which parts pass it from one net to the next. DC, AC
and Coupled Noise all solve from it, so it is the first thing to set up for any power
analysis, and it is set up once. {doc}`/explanation/power-tree` explains how FaradEye uses
it; this page is about getting it right quickly.

There are three ways in. Use the first that applies, then check and correct by hand.

## Let FaradEye find it: Auto-fill

On the setup bar at the top of the **PI setup**, open **Auto-fill**:

**Whole power tree…**
: Finds every regulator, the source each input rail comes in from, and load switches, from
  the board alone: an inductor between a switch node and a rail is a switcher, an IC between
  two decoupled rails is an LDO. A preview lists what it found, sources first, then down the
  tree. Orange cells are guesses to check; a red **Voltage** cell needs a value before **OK**.
  Untick anything it got wrong, or change its **Type**.

**One rail…**
: Pick a rail and the part that drives it. FaradEye walks out from the rail's net: two-pin
  parts that pass DC (ferrites, inductors, small resistors) become series links and the walk
  continues past them; capacitors to ground become AC capacitor models; test points and
  pull-ups are skipped; everything else becomes a load.

Both replace the VRMs, loads and links of the rails they fill (FaradEye asks first) and leave
everything else. Nothing is saved until you click **Save**.

Auto-fill finds the structure from the copper. The *numbers* — load currents, a ferrite's
DC resistance, a regulator's voltage — come from fields on the parts, or from a parts
library. **Nothing is guessed**: a load with no current is added at 0 A, a series part with no
resistance as a short, and each is named in the log so you can fill it in. To fill them once
for every board:

- put `PI_I`, `PI_R`, `PI_V` and the other {ref}`PI fields <pi-fields>` on the symbols in
  your schematic, then **Update PCB from Schematic**; or
- list the part numbers in a {ref}`pi_parts.yml <parts-library>` library. After an
  auto-fill, FaradEye offers to add the parts it had no numbers for, as stubs to fill in.

Then run Auto-fill again.

## Import it

**Import…** on the setup bar reads a power-tree file (`<design>.pdn.json`) made by
[Tomachie](https://tomachie.com) from the schematic and the parts' datasheets: every rail,
regulator, series part and load with typical and maximum currents. It saves hours of
reading datasheets. Parts it cannot place on the board are listed in the log.

## Build it by hand

The **VRMs**, **Loads** and **Series links** tabs each have **Add**, **Duplicate** and
**Remove**. Every field has a tooltip; bold fields are needed to solve.

Pins are picked in three steps: the **net**, then the **part** on it (busiest first, type to
search), then optionally the **pin numbers** (blank means every pin of that part on that
net). As you pick, FaradEye pre-fills what usually follows: a VRM's voltage from a net name
like `+3V3` or `V1P8`, the same part's ground pins, a regulator's input pins, a series
link's other side and a resistor's value. It never overwrites a value you typed.

**VRMs.** One per regulator, connector or ideal supply. Choose its type:

| Type | Use for | Input current |
|---|---|---|
| Source | Connectors, bench supplies, batteries | none (it is the root) |
| LDO | Linear regulators | output current + quiescent |
| Switcher | Buck and boost converters; multiphase with **Phases** | output power ÷ efficiency |
| Isolated | Flyback, forward, isolated modules | as a switcher, with an output ground of its own |

A VRM's **input pins** make it a load on the rail upstream: that is what links the tree. For a
switcher, the output pins are usually the inductor's output side.

**Loads.** One per part that draws current: its supply pins, its current (split evenly, or
per group of pins), optional ground pins, and a **tolerance** that decides PASS or FAIL. A
part with several supplies is several loads; **Model ▾** saves a part's supplies as a
{ref}`load model <load-models>` to reuse on every copy of it.

**Series links.** Parts that pass DC from one net to another: sense resistors, ferrite
beads, fuses, load switches, 0 Ω links. Side A pins, side B pins and a resistance, or
**Import SPICE model…** for the maker's model (used in AC as well). Without a link, the
nets either side are separate and the load beyond is unpowered.

## Check it

- The **Power tree** tab beside the 3D view ({kbd}`Ctrl+T`) draws the tree left to right.
  Every regulator should have one input, every rail a source, every load a rail.
- In the Board panel's Display, **PI Models** marks the parts of the setup in 3D, and
  clicking a marked part selects it in the setup.
- Problems that would stop a solve are listed in red on the Solve tab.

:::{tip}
Start with one rail and its ground. Solve it, look at the result, then add the next rail.
A tree that is solved rail by rail is much easier to debug than one solved all at once.
:::

Next: {doc}`dc-drop`.
