(part-fields)=
# Part fields, parts library and load models

FaradEye takes a part's numbers (a load's current, a ferrite's DC resistance, a capacitor's
ESL) from three places you control, so they are entered once and reused on every board:
fields on the part's symbol, a parts library file, and load model files. This page is the
format of each. {doc}`/how-to/power-tree` shows when they are used.

(pi-fields)=
## Where the numbers come from

For each value, the first of these that gives it wins:

1. the part's **PI\_ fields**, set on the symbol in the schematic and copied to the board with **Update PCB from Schematic**;
2. the **parts library**, `pi_parts.yml`, by the part's manufacturer part number (below);
3. for a resistor (reference `R…`) only, its resistance from its **Value** field, or, when that is not a number, a **Val** or **Value** field.

Nothing is guessed. A load with no current is added at 0 A and a series part with no resistance as a short (0 Ω), and each is named in the log's notes, to fill in.

```{list-table}
:header-rows: 1
:class: faradeye-table

* - Field
  - Sets
  - Examples
* - `PI_I`
  - A load's current: one total, or a current per group of pins
  - `230mA`, `1.2A`, `0.23`, `3,4=230mA; 12=0.4mA`
* - `PI_R`
  - A series part's DC resistance
  - `55m`, `0.1`, `55mΩ`, `0.1 ohm`, `0R1`
* - `PI_IMAX`
  - A series part's current rating, or the source's current limit
  - `2A`, `500mA`
* - `PI_PMAX`
  - A series part's power rating
  - `63mW`, `0.25W`
* - `PI_TOL`
  - A load's supply tolerance
  - `±5%`, `+/-5%`, `-3/+5%`, `±0.1V`, `±100mV`
* - `PI_ROLE`
  - What the part is, when FaradEye would take it for something else
  - `load`, `link`, `vrm`, `ignore`
* - `PI_ESL`
  - A capacitor's ESL, from its datasheet
  - `0.4nH`, `400pH`
* - `PI_ESR`
  - A capacitor's ESR, from its datasheet
  - `30m`, `5mΩ`
* - `PI_VRM`
  - A regulator's type, for {ref}`Auto-fill <power-tree-howto>`, when FaradEye can't tell from the board
  - `switcher`, `ldo`, `source`
* - `PI_V`
  - A source's or regulator's output voltage
  - `12V`, `3.3`
* - `PI_FSW`
  - A switcher's switching frequency, for Coupled Noise
  - `600kHz`, `1.2MHz`
```

Field names are upper case, exactly as above. The value's spaces at either end are ignored.

**Numbers.** A number, an optional SI prefix and an optional unit: `230mA`, `230 mA`, `2.3e-1A`, `500uA`, `500µA`. The prefixes are `p n u µ m k M`. The unit's case does not matter (`230ma` reads), and a bare number is in the base unit: amps, ohms or watts. Words (`1.2 amps`) are not read.

**PI\_I by pins.** When `PI_I` has an `=` in it, it is a list of pin groups, each `pins=current`:

- groups are separated by `;` or `|`;
- a group's pins by commas or spaces: `F7,F9=0.8A` or `F7 F9=0.8A`;
- a total and groups cannot be mixed: once there is an `=`, every part of the field must be a group;
- pins that are not on the rail are dropped, and a group left with no pins with them;
- groups set in a field have no names; to name them, use a {ref}`load model <load-models>` or the library.

A `PI_I` that cannot be read is named in the notes (`U5: PI_I '…' can't be read`), and the load gets its current from the library, else 0 A.

**When PI\_R is needed.** A resistor's value is read from its **Value** field, so a resistor needs no `PI_R`. The field is for series parts whose value is not their DC resistance:

- **ferrite beads** (`FB…`, `FL…`): the value is a part number or an impedance such as `120R@100MHz`, which is the impedance at 100 MHz, not the DC resistance (often tens of mΩ). This is why only `R…` parts have their resistance read from the value;
- **inductors** (`L…`): the value is the inductance, and the DCR is in the datasheet;
- **fuses, load switches, connectors** and any part given `PI_ROLE=link`;
- **a resistor whose value you want to override**: a 0 Ω jumper's value makes it a perfect short, and `PI_R=30m` gives its real resistance.

Without `PI_R` or a library entry, such a part is added as a short, with the note *no DC resistance (PI\_R or the library), taken as a short*.

**PI\_ROLE** changes how the walk treats the part: `load` makes it a load (even a resistor or capacitor); `link` a series part followed to its other net; `vrm` a regulator fed by the rail, added as a load (its input current); `ignore` leaves it out. Test points (`TP…`) are left out unless they have a role. Any other value is named in the notes and not used.

**PI\_IMAX and PI\_PMAX** are checked after each solve: the log lists every series part with a rating as *Series part ratings*, its current against `PI_IMAX` and its loss against `PI_PMAX`, each PASS or FAIL. On the source part, `PI_IMAX` is its current limit.


(parts-library)=
## The parts library, pi\_parts.yml

Numbers for a part kept once, for every copy of it on every board. FaradEye reads two files, when they exist: the user's, in `%APPDATA%\faradeye\pi_parts.yml` (Windows) or `~/.config/faradeye/pi_parts.yml` (Linux and macOS, or `$XDG_CONFIG_HOME/faradeye`), then the project's, beside the board. For a part in both, the project's entry wins. The Auto-fill → One rail dialog shows which files it found.

A part is looked up by its manufacturer part number: the first of its `MANUFACTURER PART NUMBER`, `MPN`, `Manufacturer_Part_Number`, `Manufacturer Part Number`, `MFR PART NUMBER`, `MFN` or `PN` fields, else its value. A part's own PI\_ fields override its library entry.

```yaml
faradeye_parts: 1
parts:
  LMH6518SQX/NOPB:                  # MPN, or the value field
    supplies:                       # as in a load model
      - {name: VA, pins: ['3', '4'], current_a: 0.23,
         tolerance: {min: -5, max: 5, unit: "%"}}
  BLM15PX121SN1D:                   # a ferrite bead
    link: {resistance_ohm: 0.055, current_max_a: 2.0}
  RC0402FR-070R1L:
    link: {power_max_w: 0.0625}     # its resistance from its value field
  TPS7A9101DSKR:
    vrm: {out_pins: ['1', '2'], voltage: 1.8, current_limit_a: 1.0}
  SIC431AED-T1-GE3:                 # a switcher, for Auto-fill power tree
    vrm: {kind: smps, fsw_hz: 600e3}
  GRM155R71C104KA88D:               # a capacitor, for AC
    cap: {capacitance_f: 100e-9, esl_h: 0.4e-9, esr_ohm: 0.03}
  TP-5000:
    role: ignore                    # load, link, vrm or ignore
```

- `supplies` are written as in a {ref}`load model <load-models>`: `current_a` or `pin_groups`, pins, ground pins and the tolerances. On a part with several supplies, each load takes the supply sharing the most pins with it, else the one whose name is in the load's name or net.
- `link`: `resistance_ohm`, `current_max_a`, `power_max_w`.
- `vrm`: its `out_pins`, `voltage` (else read from the rail's name, else 1 V with a note), `current_limit_a`, `kind` (`smps`, `ldo` or `source`, as `PI_VRM`) and `fsw_hz` (as `PI_FSW`). A part with a `vrm` entry comes early in the **Driven by** list.
- `cap`: `capacitance_f` (else read from the value field), `esl_h`, `esr_ohm`.

Unlike the fields, the library takes plain numbers in the base unit: `current_a: 0.23`, not `230mA`.

After an auto-fill that found parts with no current, resistance or capacitor values, FaradEye offers to add them to the project's `pi_parts.yml` with empty values, one entry per part number, to fill in once for every copy. Run **Auto-fill → One rail…** again after filling them. When the file's last section is not `parts:`, they go to `pi_parts.missing.yml` beside it instead, to copy in by hand.

(load-models)=
## Load models

A **load model** is a part's supplies in a YAML file of their own: for each supply its pins, current or pin groups, tolerance and heat, and for the AC analysis its target impedance, or the load step it is worked out from. One model serves every copy of a part, on this board or another. The **Model ▾** button under the Loads list (and under the AC Probes list) has:

- **Apply model file to loads…**: pick a model, then tick the loads to apply it to, each with the model supply to take beside it. Loads whose pins or name match a supply come ticked. Only what the model gives is set; pins are left as they are.
- **Add loads from model file…**: one load per supply on each part ticked. The list holds the parts that have the pins of at least one of the model's supplies; a load's net is the one its pins are on, and its ground pins are the model's or, without them, guessed as for a new load.
- **Export a part's model…**: every load and probe on one reference designator, one supply each (named after the load, less its reference), so a part with several supplies keeps them all.

On the Probes list the same menu sets targets: the model's flat target or custom points, or one from its load step and slew rate, as the target calculator works it out, with the tighter side of the supply's AC tolerance (without one, of its total tolerance of the rail's VRM voltage). A model file, by hand:

```yaml
faradeye_load_model: 1
part: XC7A35T-1CSG324C
supplies:
  - name: VCCINT
    pins: [F7, F9, H7]
    ground_pins: [A1, A10]
    current_a: 1.2              # or pin_groups: [{name: core, pins: [F7], current_a: 0.8}, ...]
    tolerance: {min: -3, max: 3, unit: "%"}     # total: V, ±V or %
    dc_tolerance: {min: -1.5, max: 1.5, unit: "%"}     # VRM accuracy + DC drop: V, ±V or %
    ac_tolerance: {min: -0.03, max: 0.03, unit: "±V"}  # ripple + transient: ±V or %
    target: {ohm: 0.01, up_to_hz: 50.0e6}      # or {points: [[1.0e3, 0.01], [1.0e8, 0.1]]}
    load_step: {step_a: 0.6, slew_a_per_us: 5}
```

Every key but `name` is optional. `dc_tolerance` and `ac_tolerance` are a load's **DC tolerance** and **AC tolerance**. Models from before 0.9.2 gave the AC tolerance as `ac_tolerance_mv` in `load_step`; that is still read, as that many mV either way.

