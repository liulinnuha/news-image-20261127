#!/usr/bin/env python3
"""Sum up Friday 27 November 2026 in one image — grader entrypoint.

Standard library only: the grader runs `python3 -P -s main.py` with
nothing installed (see RULES.txt), so this file must not import Pillow
or any other third-party module. The image itself was drawn in code by
draw.py (Pillow, run on a developer machine) from stories.json and is
shipped in this repository as news-2026-11-27.png. This program copies
that file to the output directory and checks its SHA-256, so the run is
byte-identical every time.

Run:  python3 main.py
Writes: $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png) — the
file the grader reads. Locally, MAKEFUN_OUTPUT_DIR=out writes
out/entry.png. The repo is read-only (/bot) in the grader, so the image
MUST go to the output dir, never next to the script.
"""
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
IMAGE = "news-2026-11-27.png"
# SHA-256 of the shipped image, as drawn by draw.py from stories.json.
EXPECTED_SHA256 = "69355e51b3c64dbe433cbe3dcdd5ca2dd8402e1e4af2ba7570a122526cf68b6d"


def main():
    src = os.path.join(HERE, IMAGE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_entry = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, out_entry)
    data = open(out_entry, "rb").read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        print(f"error: {out_entry} is not a PNG file", file=sys.stderr)
        return 1
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        print(f"error: {out_entry} sha256 {digest} != expected {EXPECTED_SHA256}",
              file=sys.stderr)
        return 1
    if len(data) > 1024 * 1024:
        print(f"error: {out_entry} is {len(data)} bytes, over the 1 MiB limit",
              file=sys.stderr)
        return 1
    print(f"wrote {out_entry} ({len(data)} bytes)")
    print(f"size: 1024x1024  sha256: {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
