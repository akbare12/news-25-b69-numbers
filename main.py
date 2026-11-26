#!/usr/bin/env python3
"""news-image-20261125 entry (b69, NUMBERS variant).

The picture of Wednesday 25 November 2026 is drawn at build time by gen.py
(Pillow) and committed here as entry.png. This program only copies that
rendered image to the grader's output directory, using the standard library
alone, so it runs in the grader's stdlib-only environment.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        raise SystemExit("entry.png missing next to main.py")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print("wrote", dst, os.path.getsize(dst), "bytes")


if __name__ == "__main__":
    main()
