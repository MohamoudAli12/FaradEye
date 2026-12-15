# Share a board and its results

A result is only useful if someone else can check it. FaradEye has three ways to hand one on,
depending on what the other person has.

## They only need to read it: a report

Every mode's **Solve** tab has **Report** with a format beside it:

- **HTML**: interactive plots, sortable tables and a notes box, opened in a browser.
- **PDF**: the same content with static plots, to print or attach to a review.

Reports are written to a `faradeye_reports` folder beside the setup file, named after the
board, the rail or channel, and the time. **Open report** opens the last one.

In SI mode, **Report several…** puts several solved channels in one report with a summary
table at the top.

## They want to look around: results files

**Save results…** (or **Export ▾ → Save results…** in DC) writes the solved results to a
file; **Open results…** ({kbd}`Ctrl+Shift+O`) in the same mode brings them back, on the same
board, without solving again. Each mode has its own results file type; see
{doc}`/reference/files`.

## They want to re-run it: a snapshot and its setup

Send two files:

1. A **snapshot** of the board: **Save snapshot…** ({kbd}`Ctrl+S`) writes `<board>.faradeye.json.gz`,
   the board exactly as FaradEye read it.
2. The **setup**: `<board>.faradeye-setup.yml`, beside the board. Rename it to match the
   snapshot's name.

The recipient opens the snapshot in standalone FaradEye (or **Open snapshot…** in the
plugin) and gets your board, your nets and your setup, with no KiCad and no design files. This
is also what to attach to a bug report.

## Data for other tools

- DC tables as **CSV**, and the 3D fields for **ParaView** (`.vtm`), from **Export ▾**.
- AC impedance as **CSV**, from **Export CSV…**.
- SI channels as **Touchstone** (`.s2p`, `.s4p`) or a **SPICE** subcircuit.
- A PNG of the 3D view or the plot showing: **Screenshot…** ({kbd}`F12`).
