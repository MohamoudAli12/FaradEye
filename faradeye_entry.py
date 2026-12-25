"""KiCad IPC plugin action entry point (see plugin.json).

KiCad starts this in the plugin's own venv; the work is in :mod:`faradeye.plugin_entry`.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from faradeye import plugin_entry  # noqa: E402


def main() -> int:
    return plugin_entry.main([os.path.abspath(__file__)])


if __name__ == "__main__":
    sys.exit(main())
