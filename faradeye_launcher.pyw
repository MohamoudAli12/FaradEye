"""Start FaradEye on its own with no console window: double-click this file. See
faradeye_launcher.py."""

import os
import sys

if sys.version_info < (3, 8):
    sys.exit(2)          # no console to say why; faradeye_launcher.py in a terminal says

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from faradeye.launcher.main import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(windowed=True))
