#!/usr/bin/env python3
"""news-image-20261205 entry program (Python 3.13, standard library only).

Copies the broadsheet image held in this repository to /output/entry.png,
validating the PNG signature, its dimensions (<= 1024x1024) and its size
(<= 1 MiB), then prints the sha256 of the bytes written. Deterministic:
both runs write the same bytes.
"""
import hashlib
import os
import struct
import sys

MAX_BYTES = 1048576
MAX_DIM = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def read_png_info(data):
    """Return (width, height) from a PNG byte string, or raise ValueError."""
    if data[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file: bad signature")
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise ValueError("not a PNG file: missing IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    dst = os.path.join(out_dir, "entry.png")

    with open(src, "rb") as f:
        data = f.read()

    width, height = read_png_info(data)
    if width > MAX_DIM or height > MAX_DIM:
        raise SystemExit(f"image too large: {width}x{height} (max {MAX_DIM}x{MAX_DIM})")
    if len(data) > MAX_BYTES:
        raise SystemExit(f"image too big: {len(data)} bytes (max {MAX_BYTES})")
    bit_depth, color_type = data[24], data[25]
    if bit_depth not in (1, 2, 4, 8, 16) or color_type not in (0, 2, 3, 4, 6):
        raise SystemExit(f"unsupported IHDR: bit_depth={bit_depth} color_type={color_type}")

    os.makedirs(out_dir, exist_ok=True)
    with open(dst, "wb") as f:
        f.write(data)

    with open(dst, "rb") as f:
        written = f.read()
    if written != data:
        raise SystemExit("output mismatch: bytes written differ from source")

    digest = hashlib.sha256(data).hexdigest()
    print(f"entry.png: {width}x{height}, {len(data)} bytes")
    print(f"sha256: {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
