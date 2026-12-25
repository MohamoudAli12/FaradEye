(troubleshooting)=
# Troubleshooting

The **Log** at the bottom of every board window says what FaradEye did and why it stopped.
Read it first; most problems below show up there by name. Each session's log is also kept
as a file, in `faradeye/` under the system's temporary folder.

## Installing and starting

### The FaradEye button does not appear in KiCad

Enable **Preferences → Plugins → Enable KiCad API** and restart the PCB editor. The first
start downloads a few hundred MB and can take several minutes. If the button never appears,
right-click the action in *Preferences → Plugins* and choose *Recreate Plugin Environment*.
On macOS, choose a Python 3.10–3.13 interpreter there; KiCad's own is too old.

### "FaradEye works with one KiCad at a time"

More than one KiCad project manager or PCB editor is open, and FaradEye cannot tell which
holds your board. Close the others (the message lists them) and start FaradEye from the one
you want. If the check is wrong, set the environment variable
`FARADEYE_ALLOW_MULTIPLE_KICAD=1`.

### The launcher does not set up or start

- **No suitable Python**: the launcher needs 3.10–3.13 and names the ones it found. On Linux
  also install `python3-venv`.
- **Setup failed**: the message says why; the full installer output is in `logs` beside
  FaradEye's environment. Check the network and disk space and start again, or run
  `python3 faradeye_launcher.py --repair` to start over.
- **It asks you to use a terminal**: that Python has no tkinter for the setup window. Run
  the launcher from a terminal and answer there.

### Clicking the button does not open a window

FaradEye is already open, perhaps minimised or behind KiCad: the button brings it to the
front. If it is not open, a lock file left by a crash may be in the way; the session log
names it, and deleting it from the temporary folder fixes it.

## Reading boards

### Copper is missing from a KiCad board file

Zones were saved unfilled, or filled before the last edit. FaradEye uses the fills in the
file: fill all zones in KiCad (**B**), save, and **Reload**. In the plugin, keep **Refill
zones** ticked. Boards saved by KiCad 6 or older must be opened and saved in KiCad 7 or later
first.

### An ODB++ job has nets or copper missing

- **"not an ODB++ job"**: the archive is not ODB++ (a zip of Gerbers, say). Export ODB++.
- **"no netlist"**: export the job with its netlist, or FaradEye cannot tell which copper
  is which net.
- **A net has a different name than in KiCad**: KiCad's ODB++ export writes spaces as
  underscores. Pick the net again in the setup.

### A HyperLynx file does not open, or parts are missing

A file cut short ("ends inside a block") or with pad stacks not in it must be exported again.
A part with no pads on any net is not in the file, and parts are placed at the middle of
their pads because the format does not say where they sit.

### An Altium board does not open, or looks wrong

- **Needs the optional altium-monkey package** (release zip): answer **Yes** to install it,
  or run `python3 faradeye_launcher.py --add-altium`.
- **Needs Python 3.12 or newer**: install 3.12+ and run the launcher with `--repair`, or
  reinstall with `pipx install --force --python 3.12 faradeye`.
- **Copper missing from a polygon**: repour all polygons in Altium and save.
- **A part has no 3D model**: only models embedded in the `.PcbDoc` are shown.

### No part 3D models are drawn

Tick **3D Models** under Display; it starts unticked. FaradEye exports the models with
KiCad's `kicad-cli`, from the board's `.kicad_pcb` on disk. If the log says it cannot find
`kicad-cli`, set `FARADEYE_KICAD_CLI` to its full path. For a snapshot or ODB++ job with no
KiCad board beside it, **Guess models** picks models from KiCad's library by footprint name.

## Setting up

### A net is missing from the pin pickers

Pickers offer only the nets ticked in the Board panel. Tick it; untick **Power & ground
only** (or use the filter) to find a signal net.

### A load shows DISCONNECTED, or the solve says "Cannot solve"

Before solving, FaradEye checks that every load pin reaches its VRM through copper or series
links, and its ground pins reach the ground reference. The **Notes** tab lists every pin
without a path. The cause is almost always:

- unrouted copper or an unfilled zone;
- a part in series (ferrite, fuse, sense resistor, load switch) with no **series link**
  across it;
- a rail with no source, or a VRM pin on a net not ticked.

Show the net in 3D and look for the gap.

## Solving

### The DC drop is larger than expected

Thermal reliefs, neck-downs and too few vias dominate DC drop. Look at **Current density**
with **Arrows**, and sort the **Vias** table by current. Then compare the 3D copper with your
layout tool: FaradEye sees only filled copper.

### NOT CONVERGED

The iterative solver did not reach its tolerance on a very large net group. Raise **Max
edge** on the Mesh tab to shrink the problem below the direct solvers' limit of 1M unknowns
(200k if **About → Copy version info** names SuperLU).

### Solves are slow

- Tick fewer nets, and untick net groups you do not need on the Solve tab.
- DC: raise **Max edge**.
- AC: lower **Field solves per decade**, raise **Min edge**, keep **Grade only near the
  rail** ticked.
- Check **About → Copy version info**: if it names SuperLU, SPARTA did not load, and the log
  says why.

Large planes are cheap to solve; long, fine traces are not.

### An AC curve looks wrong

- Check the notes for capacitors left out for having no model.
- Check ESL and ESR units (nH and mΩ are easy to mix up).
- Check the probe's ground pins are on the ground being solved.
- A rise toward low frequency is expected: the regulator is not in the AC model.
- If resonances look jagged, raise **Points per decade** on the Sweep tab.

## Reporting a bug

Open an [issue](https://github.com/MohamoudAli12/FaradEye/issues) and attach:

- the session's `.log` (and `.crash.log` if there is one);
- **About → Copy version info**;
- if you can, a board **snapshot** and its setup `.yml` that show the problem (see
  {doc}`share-results`).
