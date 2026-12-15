(power-tree)=
# The power tree

Copper alone does not say where current goes in or comes out. The **power tree** supplies
that: which pads a regulator drives, which pads draw current and how much, and which parts
carry current from one net to another. DC, AC and Coupled Noise all read it, so it is
described once. {doc}`/how-to/power-tree` shows how to build one; this page explains the
model behind it.

## Net groups

FaradEye solves copper one **net group** at a time. A group is a net plus every net joined to
it by a series link: `+3V3` and `+3V3_FILT` either side of a ferrite bead are one group,
solved together with the bead's resistance between them. Each group is driven by at most one
VRM. Ground nets used by VRM or load ground pins are groups of their own.

## Solving from the leaves back

A VRM's **input pins** make it a load on the rail upstream. FaradEye solves the tree from
the leaves toward the source: the rails furthest downstream first, then each VRM's input
current — from its output current and its efficiency (switcher) or quiescent current (LDO) —
is applied as a load on the rail feeding it. So a 12 V input rail carries the current of
everything it feeds, through every conversion, and the whole chain solves at once.

That is also why an *unticked* group does not break the tree: a VRM feeding it becomes an
ideal source, and one fed by it a constant load.

## Voltage reference

Voltages are measured against the source's ground, held at 0 V. When ground pins are given,
the ground copper is solved too and a load's ground rises above 0 V. What a chip actually
gets is its **effective voltage**: supply minus ground at its pins. That is what is compared
with the tolerance.

**Drop and boost.** A pin below the regulated voltage is a *drop*. With remote sense, the
regulator raises its output to hold a point further down the copper, so pins between it and
the sense point sit *above* the regulated voltage: a *boost*. A load is judged by its worst
pin either way.

**Isolated converters** have a second ground. Their output ground pins hold the output
side's ground at 0 V, as a source's do; their input current returns on the input side's
ground. The two grounds must not be joined by DC: a converter with tied grounds is a plain
switcher.

## How Auto-fill recognises parts

Auto-fill reads the structure from the copper, in order of how sure it can be:

- A part's own `PI_VRM` field, or a library entry, settles it.
- A **switcher** is an inductor between a switch node and a rail: the switch node has an IC
  or FET on it and no capacitor to ground; the rail has one. Where its feedback divider sits
  tells buck from boost. Several inductors to one output are its phases.
- An **LDO** is an IC on exactly two decoupled rails with at most one signal to another part.
  A part with more (a level translator, a buffer on two supplies) is a load on both rails.
  Two rails at the same voltage are a load switch, left as a load.
- A **switch** is a transistor joining an otherwise unfed rail to a fed one: it becomes a
  series link with the part's on-resistance.
- A **source** is placed on each input rail still unfed: on its connector, else the
  transistor or diode the power comes in through.

Walking a rail, two-pin parts that pass DC become series links and the walk continues
through them; capacitors to ground become AC models; test points, pull-ups and parts not
fitted (KiCad's DNP) are skipped; everything else is a load.

**Ground** is found the same cautious way: grounds already in the setup first, then nets named
like grounds (`GND`, `PGND`, `AGND`, `VSS`…), then the board's biggest net if it is not named
like a rail.

## Nothing is guessed

The structure can be read from copper; the *numbers* cannot. A load's current, a ferrite's DC
resistance, a capacitor's ESL come only from the part's fields, the parts library, or (for a
resistor) its value. A missing number is left at zero — 0 A, a short — and named in the notes,
never invented. A plausible-looking guess would make a result look trustworthy that is not;
an obvious zero is found and fixed. {doc}`/reference/part-fields` gives the formats.
