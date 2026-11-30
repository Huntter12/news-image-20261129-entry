#!/usr/bin/env python3
"""Deliver the finished front page to the harness.

build.py renders entry.png next to this file; this entrypoint copies
that file into the directory the harness reads from. Standard library
only; nothing is rendered here, so the bytes are exactly the ones
build.py produced (and verified deterministic).
"""
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMAGE = HERE / "entry.png"


def run() -> int:
    if not IMAGE.is_file():
        print("entry.png is missing — run python3 build.py first",
              file=sys.stderr)
        return 1
    target_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "entry.png"
    shutil.copyfile(IMAGE, target)
    print(f"entry.png delivered to {target} "
          f"({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
