#!/usr/bin/env python3
"""Cutest Cat Picture Showdown -- entry program (stdlib only).

Writes the entry image to /output/entry.png.

The picture is a kitten peeking out of a cardboard box: big green eyes,
pink nose and blush, little paws on the rim, a red ball of yarn on the
floor beside the box, warm peachy light with soft bokeh. It was drawn
procedurally (vector shapes, supersampled and downscaled) during the
build; the finished pixels ship in cat.png next to this file, and this
program reproduces them byte for byte so the run is deterministic and
needs no third-party package.

Usage:
    python3 main.py
    # writes /output/entry.png (1024x1024 PNG, ~122 KiB)
"""

import hashlib
import os
import sys

# PNG signature (first 8 bytes) + the IHDR size fields we expect.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1_048_576  # gate cap: at most 1 MiB


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "cat.png")
    with open(src, "rb") as fh:
        data = fh.read()

    if not data.startswith(PNG_SIGNATURE):
        print("cat.png is not a PNG file", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"cat.png is {len(data)} bytes, over the 1 MiB gate cap",
              file=sys.stderr)
        return 1

    # Read width/height out of the IHDR chunk (bytes 16..24, big-endian),
    # after confirming the first chunk really is IHDR.
    if data[12:16] != b"IHDR":
        print("cat.png has no IHDR chunk", file=sys.stderr)
        return 1
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        print(f"unexpected size {width}x{height}, want "
              f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}", file=sys.stderr)
        return 1

    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as fh:
        fh.write(data)

    digest = hashlib.sha256(data).hexdigest()
    print(f"wrote {out_path}: {width}x{height} PNG, {len(data)} bytes, "
          f"sha256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
