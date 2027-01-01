from __future__ import annotations

import argparse
import sys
from .constants import DEV, SITE, TOOL_NAME, VERSION
def main() -> None:
    ap = argparse.ArgumentParser(prog=TOOL_NAME, description="Text sleuth and cryptanalysis workbench (desktop window).",
                                 epilog=f"{DEV} · {SITE}")
    ap.add_argument("--version", action="version", version=f"{TOOL_NAME} {VERSION}")
    ap.parse_args()
    try:
        import tkinter
        from .gui import OSltGUI
    except ImportError as e:
        raise SystemExit(f'ODecipher: cannot open the window, tkinter/X11 libraries are required ({e})')
    try:
        app = OSltGUI()
    except tkinter.TclError as e:
        print(f"{TOOL_NAME}: the window cannot be opened: {e}\n"
              "This tool needs a desktop session.", file=sys.stderr)
        sys.exit(1)
    try:
        app.mainloop()
    except KeyboardInterrupt:
        app.destroy()
