(files)=
# Files FaradEye reads and writes

FaradEye's own files all carry `faradeye` in their extension, and a board's files sit beside
the board and share its name. That is how a setup finds its board in any format, and how a
folder of results stays readable.

## Inputs

| File | What it is |
|---|---|
| `.kicad_pcb`, ODB++ (`.zip`, `.tgz`, folder), `.hyp`, `.PcbDoc`, `.PrjPcb` | Board files; see {doc}`/how-to/open-a-board` for each format's caveats |
| `<design>.pdn.json` | A power tree from [Tomachie](https://tomachie.com), read by **Import…** |
| `pi_parts.yml` | The {ref}`parts library <parts-library>`: numbers per part number. Read from beside the board and from your user config folder |
| `*.faradeye-load.yml` | A {ref}`load model <load-models>`: one part's supplies |
| `.ibs` | IBIS buffer models for SI channels, a board's or a schematic's |
| `.sNp` | A chip package's Touchstone model, for AC die probes |
| SPICE subcircuits | Maker models for series links and capacitors; stored inside the setup once imported |

## The setup

`<board>.faradeye-setup.yml` holds everything you set up, for every mode: ticked nets, power
tree, mesh and thermal settings, capacitor models, probes, aggressors and victims, channels,
and a stackup edited in the Stackup window. It is plain YAML, written on **Save** and before
every DC solve, and safe to keep in version control beside the board.

## Boards and schematics FaradEye writes

| File | What it is |
|---|---|
| `*.faradeye.json.gz` | A board **snapshot**: the board as FaradEye read it. Opens anywhere, without the design files |
| `*.faradeye-sch.json` | A schematic channel drawing, with its layout edits |

## Results

Each mode saves its results in its own file type, opened again with **Open results…** in
that mode:

| File | Mode |
|---|---|
| `*.faradeye-dc-results`, `*.faradeye-dc-thermal-results` | DC, and DC with the electro-thermal solve |
| `*.faradeye-ac-results` | AC, every rail solved |
| `*.faradeye-noise-results` | Coupled Noise, every solved aggressor |
| `*.faradeye-si-results` | SI, every solved channel and the Quick Scan |

Exports for other tools: `.csv` tables, `.vtm` 3D fields (ParaView), `.s2p`/`.s4p`
Touchstone, SPICE `.subckt`, and PNG screenshots.

## Reports

HTML or PDF, written to `faradeye_reports/` beside the setup, named after the board, the
rail or channel, and the date and time.

## FaradEye's own

- **Settings** (theme, folded panels, recent files): one INI file in your user config
  folder.
- **Standalone environment** (release zip): the packages the launcher installed, in your
  user's application data (`%LOCALAPPDATA%\FaradEye`, `~/Library/Application Support/FaradEye`
  or `~/.local/share/faradeye`), with the launcher's `logs` beside it.
- **Session logs**: `faradeye-<date>-<time>-<pid>.log` (and `.crash.log`) in `faradeye/`
  under the system's temporary folder. The last few sessions are kept.
- **Lock files** in the temporary folder while FaradEye is open, so a second start brings the
  first to the front. One left by a crash is ignored.

## Older files

Setups saved as `.faradeye-setup.json` before 0.8.0 still open, with a warning, and are
saved as `.yml`. DC results from 0.7 and earlier (`.faradeye-results`, Python pickles) open
only after FaradEye asks, since a pickle can run code. Files from the KiPI-SI name are not
read.
