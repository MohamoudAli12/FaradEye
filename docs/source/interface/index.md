# Interface

A reference for every part of FaradEye's window. Almost every button, box and table also has a tooltip.

(folding-panels)=
## Folding the panels away

The **Board** panel on the left, the setup on the right and the **Log** at the bottom each have a fold button at the right of their title (**«**, **»** and **⌄**). A folded side panel becomes a thin rail with a button that opens it again, a badge for each section (on the Board rail, **Nets**, **Copper layers**, **Display** and **Info**: clicking one opens the panel at that section) and the panel's name down the side. The folded Log is one line showing its last message and the progress bar, so a solve that ends or fails still shows. The 3D view and the plots grow into the space.

**Focus** (**Ctrl+Shift+F**), at the right of the view's tabs, folds all three away at once; it then reads **Restore** and opens them again. Each panel stays folded or open the next time FaradEye starts. FaradEye opens the Log by itself when it has something for you to read, such as the notes after **Import…** or **Auto-fill**.

The panels' badges and the checked mode button take the colour of the mode: green in the Power Integrity modes, violet in Signal Integrity.

```{toctree}
:maxdepth: 2

toolbar
stackup
board-panel
view3d
keyboard-shortcuts
log
```
