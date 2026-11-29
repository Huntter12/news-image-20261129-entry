#!/usr/bin/env python3
"""Hand the finished front page to the harness.

Only the standard library is used here. build.py renders entry.png;
this module copies that file into the directory the harness reads from.
"""
import sys
from pathlib import Path

ENTRY = "entry.png"
OUT_VAR = "MAKEFUN_OUTPUT_DIR"
FALLBACK_DIR = "/output"


def deliver() -> int:
    """Copy entry.png next to this file into the harness output dir."""
    here = Path(__file__).resolve().parent
    src = here / ENTRY
    if not src.is_file():
        print(f"{ENTRY} is missing — run build.py first", file=sys.stderr)
        return 1
    import os

    dest_dir = Path(os.environ.get(OUT_VAR, FALLBACK_DIR))
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / ENTRY
    dest.write_bytes(src.read_bytes())
    print(f"entry delivered to {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(deliver())
