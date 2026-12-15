# Explanation

Why power and signal integrity matter, the physics behind each analysis, how FaradEye turns a
layout into numbers, and how far to trust them. Nothing here is needed to press the buttons;
all of it helps in deciding what a result means.

## Start here

- {doc}`introduction` — what power integrity is and why it is worth simulating.
- {doc}`how-faradeye-works` — one board model, four analyses, and what you are responsible
  for.
- {doc}`power-tree` — net groups, solving order, voltage references and how Auto-fill reads a
  board.

## The analyses

- {doc}`mesh` — how copper becomes triangles, and why the mesh grades itself.
- {doc}`dc` — voltage drop as a field problem.
- {doc}`thermal` — copper losses heating the board, and the board heating the copper.
- {doc}`ac` — PDN impedance, mounting inductance, targets and the regulator's bandwidth.
- {doc}`noise` — a switcher as a noise source, and the three ways it couples.
- {doc}`si` — cross-sections, vias, S-parameters, eyes and COM.
- {doc}`reading-si-results` — what good and bad look like in every SI plot.
- {doc}`solvers` — the sparse solvers underneath: SPARTA, PARDISO and the rest.

## Limits

- {doc}`scope` — what simulation finds, what FaradEye does not model, and further reading.

```{toctree}
:hidden:

introduction
how-faradeye-works
power-tree
mesh
dc
thermal
ac
noise
si
reading-si-results
solvers
scope
```
