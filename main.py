#!/usr/bin/env python3
"""Deliver the rendered front page to the harness.

Stdlib only. The page itself is produced by build.py; this entrypoint
just places the finished entry.png where the harness expects it.
"""
import os
import shutil
import sys

OUT_ENV = "MAKEFUN_OUTPUT_DIR"
DEFAULT_OUT = "/output"
FILENAME = "entry.png"


def main():
    base = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(base, FILENAME)
    if not os.path.exists(source):
        print("missing %s: run build.py first" % FILENAME, file=sys.stderr)
        return 1
    target_dir = os.environ.get(OUT_ENV, DEFAULT_OUT)
    os.makedirs(target_dir, exist_ok=True)
    target = os.path.join(target_dir, FILENAME)
    shutil.copyfile(source, target)
    print("entry delivered to %s" % target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
