#!/usr/bin/env python3
"""Ship the built front page to the harness output folder.

Stdlib only: reads entry.png next to this file and copies it to the
directory named by MAKEFUN_OUTPUT_DIR (default /output).
"""
import os
import shutil
import sys


def run():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    dest_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not os.path.isfile(src):
        print("entry.png missing — run build.py first", file=sys.stderr)
        return 1
    os.makedirs(dest_dir, exist_ok=True)
    shutil.copyfile(src, os.path.join(dest_dir, "entry.png"))
    print("wrote %s" % os.path.join(dest_dir, "entry.png"))
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
