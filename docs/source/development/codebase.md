# How the code is organised

The layout follows one rule: **a board is a board, wherever it came from.** Everything after
reading works on the board model alone, so each layer below may use the ones above it in this
list, never the reverse.

`faradeye/core/` — shared by every analysis
: The board model (`model/`, including the snapshot that is the model on disk), copper
  geometry, the mesher (`mesh/`, kept separate because of Triangle's licence), the sparse
  solvers, 3D mesh building, progress reporting, and file helpers. Nothing here knows about a
  mode, a window or KiCad.

`faradeye/sources/` — where boards come from
: One package per source, each turning its format into the board model. `registry.py` is the
  list of file formats the Open dialog offers: add a format there and it appears everywhere.
  Only `sources/kicad_ipc` talks to a running KiCad, and only the entry points may import it
  (`tests/core/test_layering.py` checks).

`faradeye/dc/`, `ac/`, `noise/`, `si/` — one package per analysis
: Each holds its model (what the setup says), its solver, its reports, and in `gui/` its
  setup panel and plots. The power tree lives in `dc/pi/` because DC introduced it; AC and
  Coupled Noise import it from there rather than keeping copies.

`faradeye/schematic/` — the schematic editor
: Its model and file format, the build that lays a drawing out as a board model (so the SI
  engine solves it unchanged), the layout editor, and the window.

`faradeye/gui/` — the application shell
: The board window, start screen, 3D viewer, theme and the small widgets every mode shares
  (cards, folding docks, unit spin boxes, the setup bar, report option). A widget used by
  two modes belongs here, not in either mode.

`faradeye/launcher/` — the release-zip launcher
: Standard library only, because it runs before any dependency is installed.

Entry points
: `faradeye/__main__.py` (standalone and command line) and `faradeye/plugin_entry.py` (the
  KiCad action), which KiCad reaches through `faradeye_entry.py` and `plugin.json`, or through
  the plugin `faradeye --install-kicad-plugin` writes. `faradeye/host.py` records which one started the app.

Beside the package: `examples/` (each example board with the script that generates it),
`tests/`, `docs/` and `pcm/` (the KiCad package).

## Where new code goes

- A new **board format**: a package under `sources/` producing the board model, and one line
  in `sources/registry.py`.
- A new **result field or check** in a mode: that mode's package; its panel in the mode's
  `gui/`.
- Something **two modes need**: extract it to `core/` (computation) or `gui/` (widgets) and
  use it from both. The capacitor models, power tree and report option already work this way.
- A new **SI interface**: its entry in `si/protocols.py`, which every channel, scan and report
  reads.
