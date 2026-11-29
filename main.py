#!/usr/bin/env python3
"""Copy-entrypoint for THE SUNDAY GLOBE (news-image-20261129 v1).

Stdlib only: copies the pre-rendered entry.png next to this file to
/output/entry.png (or $MAKEFUN_OUTPUT_DIR). The grader runs bare
Python 3.13 with no Pillow and no system fonts, so this file must
import nothing beyond the standard library.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    shutil.copyfile(src, os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
