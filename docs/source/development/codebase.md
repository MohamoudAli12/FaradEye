# Codebase layout

| Path | Purpose |
|---|---|
| `faradeye_entry.py`, `plugin.json` | KiCad IPC plugin action (runs FaradEye as the plugin) |
| `faradeye/__main__.py` | `python -m faradeye` / `faradeye`: standalone, or the plugin with `FARADEYE_HOST=plugin` |
| `faradeye_launcher.py`, `.pyw` | Standalone launcher: sets up FaradEye's environment on the first start, then starts FaradEye in it |
| `faradeye/launcher/` | The launcher itself, standard library only: environment, Python discovery, package list, installer and setup screens |
| `faradeye/host.py` | Plugin or standalone: how FaradEye was started |
| `faradeye/core/` | Shared by every analysis: board model, copper geometry, meshing, sparse solvers, 3D meshes, progress reporting |
| `faradeye/sources/` | Where boards come from: the running KiCad (IPC), `.kicad_pcb` files, ODB++, HyperLynx, Altium (optional) and snapshots |
| `faradeye/dc/` | DC analysis: conduction FEM, power-tree setup and solve, thermal, reports, results views and panel |
| `faradeye/ac/` | AC analysis: PDN impedance over frequency, field solver and sweep, targets, transient, report and panel |
| `faradeye/noise/` | Coupled Noise analysis: waveforms, hot loop parasitics, coupling extraction, victim solves, report and panel |
| `faradeye/si/` | Signal Integrity: 2D cross-section field solver, via models, channel circuit, S-parameters, IBIS, transient, eyes and equalisers, Quick Scan, report and panel |
| `faradeye/gui/` | PySide6 application shell shared by every mode: main window, mode switch, 3D viewer, worker threads, About and Help |
| `faradeye/compat.py` | Opens results files saved by earlier versions, from before modules moved |
| `docs/` | This documentation (Sphinx, in `source/`), the changelog, research notes and screenshots; **Help** opens the published site |
| `examples/` | Example boards as snapshots with their PI setups, and the scripts that generate them |
