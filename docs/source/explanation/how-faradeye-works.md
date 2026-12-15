(how-it-works)=
# How FaradEye works

FaradEye is built around one idea: **every result comes from the copper itself**. Planes,
thermal reliefs, necked traces, via counts, anti-pads and cross-sections are not entered as
estimates; they are read from the layout and solved. What you describe by hand is only what
the copper cannot say: which parts are regulators and loads, what they draw, and what drives
and receives a signal.

## One board model, four questions

```{raw} html
<figure class="faradeye-svg">
<svg viewBox="0 0 680 250" width="100%" role="img" aria-label="Board sources (KiCad, ODB++, HyperLynx, Altium, snapshot, schematic) feed one board model; it and the setup feed four analyses: DC, AC, Coupled Noise and SI; each produces 3D results, tables and reports">
<g font-family="sans-serif" font-size="13" text-anchor="middle">
<rect class="svg-cu" x="10" y="20" width="150" height="210" rx="10" opacity="0.25"/>
<text x="85" y="45" font-weight="bold" fill="currentColor">Sources</text>
<text x="85" y="75" fill="currentColor">KiCad (live)</text>
<text x="85" y="98" fill="currentColor">.kicad_pcb</text>
<text x="85" y="121" fill="currentColor">ODB++ · HyperLynx</text>
<text x="85" y="144" fill="currentColor">Altium</text>
<text x="85" y="167" fill="currentColor">Snapshot</text>
<text x="85" y="200" fill="currentColor">Schematic → layout</text>
<path d="M165 125 L215 125" stroke="currentColor" stroke-width="2" marker-end="url(#a)"/>
<rect x="220" y="70" width="150" height="110" rx="10" fill="none" stroke="currentColor" stroke-width="2"/>
<text x="295" y="105" font-weight="bold" fill="currentColor">Board model</text>
<text x="295" y="128" fill="currentColor">copper · stackup</text>
<text x="295" y="148" fill="currentColor">pads · vias · parts</text>
<rect x="220" y="195" width="150" height="40" rx="10" fill="none" stroke="currentColor" stroke-dasharray="5 4"/>
<text x="295" y="220" fill="currentColor">Setup (.yml)</text>
<path d="M375 125 L430 50 M375 125 L430 100 M375 125 L430 150 M375 125 L430 200" stroke="currentColor" stroke-width="2" fill="none"/>
<g font-weight="bold">
<rect x="435" y="30" width="110" height="36" rx="8" fill="#2e7d32" opacity="0.85"/><text x="490" y="53" fill="#fff">DC</text>
<rect x="435" y="82" width="110" height="36" rx="8" fill="#2e7d32" opacity="0.85"/><text x="490" y="105" fill="#fff">AC</text>
<rect x="435" y="134" width="110" height="36" rx="8" fill="#2e7d32" opacity="0.85"/><text x="490" y="157" fill="#fff">Coupled Noise</text>
<rect x="435" y="186" width="110" height="36" rx="8" fill="#7c4dff" opacity="0.85"/><text x="490" y="209" fill="#fff">SI</text>
</g>
<text x="615" y="110" fill="currentColor">3D results</text>
<text x="615" y="132" fill="currentColor">PASS/FAIL</text>
<text x="615" y="154" fill="currentColor">reports</text>
</g>
<defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="currentColor"/></marker></defs>
</svg>
<figcaption>Every source becomes the same board model; every analysis reads it and the one setup file.</figcaption>
</figure>
```

Whatever the board came from — the running KiCad, a file, or a schematic laid out by the
schematic editor — it is turned into one **board model**: each net's copper on each layer as
polygons, the stackup, the pads and vias, and the parts with their fields. A saved
**snapshot** is exactly this model, which is why it opens anywhere.

The four analyses read the same model and the same **setup file**. The power modes share the
power tree; Coupled Noise also reuses AC's capacitor models and probes; SI has its own
channels but the same stackup and nets. Switching mode never loses another mode's work.

## From copper to numbers

Each analysis turns geometry into a solvable problem in its own way, because each question
lives at a different scale:

| Analysis | Geometry it solves | Method | Page |
|---|---|---|---|
| DC | Each net group's copper, layer by layer, joined by vias | 2D finite elements on a triangle mesh; one sparse linear system | {doc}`dc`, {doc}`mesh` |
| Thermal | The whole board, a temperature per layer | The same mesh, coupled to DC until both agree | {doc}`thermal` |
| AC | The rail and ground as a plane pair, with capacitors mounted | Field solves at chosen frequencies, interpolated over a dense sweep | {doc}`ac` |
| Coupled Noise | Hot loops through the copper; victim traces cut into cross-sections | Quasi-static coupling per segment, each victim a line solved at every harmonic | {doc}`noise` |
| SI | Each trace cut every ~1 mm into 2D cross-sections; vias as 3D models | Per-section RLGC, cascaded to S-parameters, then eyes and transients | {doc}`si` |

The heavy lifting in every case is a large sparse system; {doc}`solvers` explains how they
are solved, and why PARDISO helps.

## Plugin and standalone are one program

The plugin and the standalone app are the same code with a different **source** for the
board. The plugin talks to KiCad through its IPC API (and can refill zones before reading);
standalone reads files. Everything after the board model — setup, solve, results, reports —
is shared, which is why a setup made in one opens in the other.

## What you are responsible for

The solver does the copper. You supply the parts' behaviour, and the answer is only as good
as that:

- **Worst-case loads**: maximum currents, realistic load steps.
- **Effective capacitance**: after DC bias, aging and tolerance (FaradEye can derate if
  told the voltage rating and dielectric).
- **Edges and frequencies** of switchers, and **buffers** of signal drivers.
- **The stackup**: the materials and thicknesses the fab will actually build.

{doc}`scope` lists what each analysis leaves out.
