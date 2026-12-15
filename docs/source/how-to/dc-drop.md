(dc-howto)=
# Check DC voltage drop, current and heat

**Goal:** confirm every load gets its voltage at full current, and find the copper and vias
that carry too much. You need a {doc}`power tree <power-tree>` first.

## 1. Set worst-case currents

DC results are only as pessimistic as the currents you give. Use each load's **maximum**
current, not its typical, and give every load a **tolerance** so it can PASS or FAIL. Where a
datasheet splits the tolerance into DC and AC shares, the DC share is what this analysis
spends.

## 2. Choose the mesh

The **Mesh** tab's **Max edge** is the largest triangle edge in millimetres. FaradEye grades
the mesh finer around pads, vias and narrow copper on its own, so the default suits most
boards; lower it only to confirm a result has converged (solve twice and compare). **Via
plating** sets each via type's plating thickness and fill.

## 3. Turn on the thermal model if heat matters

The **Thermal** tab's **electro-thermal co-simulation** makes copper losses heat the board,
and the warmer copper's higher resistance raise the drop, iterating until the two agree. Turn
it on for high-current rails, thin inner layers and anything near a temperature limit. Set
the ambient temperature, the airflow and the limits each layer is judged against.

The model is steady-state and board-only (no heatsinks, no enclosure): it finds weak copper,
not the system's final temperature. See {doc}`/explanation/thermal`.

## 4. Solve

On the **Solve** tab:

- **Net groups to solve** lists every rail with its ground. Untick the ones not routed or
  modelled yet: a VRM feeding an unticked group is replaced by an ideal source, one fed by it
  by a constant load, and the **Notes** results tab says what changed.
- Anything that stops the solve is listed in red above the button.
- Click **Solve all** ({kbd}`Ctrl+Enter`). Rails are solved from the leaves back to the source,
  so each regulator's input current includes everything downstream. **Esc** cancels.

After a solve, **Report** beside the button writes the shown results as an HTML or PDF
report next to the board.

## 5. Read the verdict, then the picture

Start with the tables under **Results**, then use the 3D view to find out *why*.

```{figure} /images/dc-voltage.png
:alt: DC results: voltage on the VCORE plane in 3D, the Loads table below the Solve button

Pick a net group and a field; the tables below give PASS/FAIL.
```

| Results tab | Look for |
|---|---|
| **Loads** | Any FAIL; the worst pin's distance from the target. Voltages can be shown in V, mV or % from the target. |
| **VRMs** | Output and input current against the current limit; input out of range or below dropout. |
| **Series links** | Current and loss against the part's rating. |
| **Vias** | Vias over the via current limit. Sort by current: one via carrying most of a group's current is a red flag. |
| **Losses** | Where the power goes, by layer, via and conversion. |
| **Thermal** | The hottest copper per layer against its limit (after an electro-thermal solve). |
| **Notes** | Every assumption, unconnected pin and default the solve used. Read it once. |

Then in 3D, with the failing rail selected:

- **Voltage** shows where the drop happens: a steep colour change over a short distance is
  a bottleneck.
- **Current density** with **Arrows** shows where the current is forced through too little
  copper: neck-downs between holes, thermal reliefs on high-current pads, a pour squeezed past
  a connector.
- **Via current** colours every via; **Temperature** shows the hot spots.
- **Color scale** narrows the range to look closer. Click the copper to probe a value.

```{figure} /images/dc-via-current.png
:alt: Via current coloured on every via of the multiphase buck

Via current: each via coloured by the current it carries.
```

{doc}`/explanation/scope` lists the problems DC analysis typically finds and their usual
fixes.

## Variations

**Remote sense.** Give the VRM **Sense pins** at the load (and **Ground sense pins** for
the return). The regulator then holds the voltage at that point, and copper upstream of it
sits *above* the target: a **boost**, judged against the tolerance like a drop.

**Multiphase regulators.** Set **Phases** on the VRM. Each phase has its own output and
input pins; the current is shared by the copper, so an unbalanced layout shows as unequal
phase currents in the VRMs table.

**Ground drop.** Give loads and VRMs their ground pins and the ground net is solved too. A
load is then judged on supply minus ground at its pins.

**Isolated converters.** Type **Isolated**: the output side's ground is held at 0 V by its
output ground pins, and the input current returns on the input side's ground.

## Keep the results

**Export ▾** saves the tables as CSV, the 3D fields for ParaView (`.vtm`), or the whole solve
to reopen later with **Open results…** ({kbd}`Ctrl+Shift+O`). See {doc}`share-results`.
