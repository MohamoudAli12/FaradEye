"""Open the schematic editor on its own, from a terminal or the standalone launcher's
Python:

    python -m faradeye.schematic                 # a new, empty schematic
    python -m faradeye.schematic link.faradeye-sch.json

The same as ``python -m faradeye --schematic`` (or with the file): FaradEye's own start, so
the Start screen, single instance and logging are FaradEye's.
"""

from __future__ import annotations

import argparse
from typing import List, Optional


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m faradeye.schematic",
                                 description="FaradEye schematic editor (experimental)")
    ap.add_argument("file", nargs="?", help="a schematic file to open")
    args = ap.parse_args(argv)
    from faradeye.__main__ import SCHEMATIC_EXTENSION, main as faradeye_main
    if args.file:
        if not args.file.lower().endswith(SCHEMATIC_EXTENSION):
            ap.error(f"the file must be a schematic (*{SCHEMATIC_EXTENSION})")
        return faradeye_main([args.file])
    return faradeye_main(["--schematic"])
