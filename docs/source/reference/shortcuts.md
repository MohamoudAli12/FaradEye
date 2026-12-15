(shortcuts)=
# Keyboard shortcuts

Every button's tooltip names its key, so the app itself is the quickest place to look. On
macOS, **Ctrl** is **Command**.

## Board window

| Key | Does |
|---|---|
| {kbd}`Ctrl+1` … {kbd}`Ctrl+4` | DC / AC / Coupled Noise / Signal Integrity mode |
| {kbd}`Ctrl+Enter` | The current mode's Solve, when it can be pressed |
| {kbd}`Esc` | Cancel the running task |
| {kbd}`Ctrl+O` | Open… (standalone) or Open snapshot… (plugin) |
| {kbd}`F5` | Reload the board |
| {kbd}`Ctrl+S` | Save snapshot… |
| {kbd}`Ctrl+Shift+O` | Open results… |
| {kbd}`F12` | Screenshot… of the 3D view or the plot showing |
| {kbd}`Ctrl+L` | Stackup window |
| {kbd}`Ctrl+T` | Power tree |
| {kbd}`Ctrl+Shift+F` | Focus: fold the side panels and the log away, and back |
| {kbd}`F11` | Full screen for a panel pulled out of the window |
| {kbd}`F1` | These docs |

In the 3D view (after clicking in it, so letters still reach lists and text boxes):
{kbd}`Home` isometric, {kbd}`Z` top, {kbd}`Shift+Z` bottom.

## Schematic window

| Key | Does |
|---|---|
| {kbd}`S` {kbd}`T` {kbd}`E` {kbd}`M` {kbd}`K` {kbd}`V` | Select, driver, receiver, line, coupled lines, via |
| {kbd}`R` {kbd}`C` {kbd}`L` | Series resistor, capacitor, inductor |
| {kbd}`Shift+R` {kbd}`Shift+C` {kbd}`Shift+L` | Resistor, capacitor, inductor to ground |
| {kbd}`W` | Wire |
| {kbd}`H` | Add an SI channel |
| {kbd}`Space` | Turn the part being placed, or the selection |
| {kbd}`Esc` | End the current tool |
| {kbd}`Ctrl+K` | Check and lay out |
| {kbd}`F5` | Simulate |
| {kbd}`Ctrl+Z` / {kbd}`Ctrl+Shift+Z` | Undo / redo |
| {kbd}`Ctrl+C` {kbd}`Ctrl+X` {kbd}`Ctrl+V` | Copy, cut, paste (with the wires between parts) |
| {kbd}`Ctrl+D` / {kbd}`Del` / {kbd}`Ctrl+R` | Duplicate / delete / rotate |
| {kbd}`Ctrl+0` | Fit the sheet |
| {kbd}`Ctrl+S` / {kbd}`Ctrl+O` | Save / open |

In the **Layout** tab: {kbd}`S` selects, {kbd}`X` routes, {kbd}`F` fits.

:::{note}
For contributors: the board window's keys are defined in one table, `KEYS` in
`faradeye/gui/main_window.py`; the schematic's with each action in
`faradeye/schematic/gui.py`. Change them there and this page follows by hand.
:::
