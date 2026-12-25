# License

FaradEye is free software: you can redistribute it and/or modify it under the terms of the
[GNU General Public License](https://github.com/MohamoudAli12/FaradEye/blob/main/LICENSE) as published by the Free Software Foundation, either
version 3 of the License, or (at your option) any later version. It is distributed WITHOUT
ANY WARRANTY; see the license for details. FaradEye is copyright © 2026 Mohamoud Ali; KiPI, which it is built on,
is copyright © 2026 Drew Maatman.

**Note on the mesher.** FaradEye meshes copper with Jonathan Shewchuk's
[Triangle](https://www.cs.cmu.edu/~quake/triangle.html), through the
[`triangle`](https://pypi.org/project/triangle/) Python package. Triangle is not open source
in the OSI sense. Its author's terms allow free use and redistribution, but it **may not be
sold or included in commercial products without a license from its author**. Using FaradEye for
your own design work is fine. The meshing code is isolated in `faradeye/core/mesh/` for this reason.

**Note on the solver.** FaradEye's sparse direct solver,
[`sparta-solver`](https://pypi.org/project/sparta-solver/), is licensed under the AGPL-3.0;
the AGPL-3.0 and FaradEye's GPL-3.0 may be combined (section 13 of each).

**Note on the Altium reader.** Altium boards are read with the
[`altium-monkey`](https://pypi.org/project/altium-monkey/) package, licensed under the
AGPL-3.0. A pip, pipx or uv install includes it on Python 3.12 or newer; the release zip
installs it only when asked (`faradeye_launcher.py --add-altium`). The AGPL-3.0 and FaradEye's GPL-3.0 may be combined (section 13 of each).

The other dependencies are under permissive licenses, apart from PySide6 (LGPL-3.0). All of
them are compatible with the GPL.

The author of FaradEye prohibits the package from inclusion in commercial software. Use it, fork it, and modify it to your heart's content.
