#!/usr/bin/env python3
"""Check a photo or signature file against the limits in an exam notice."""
import argparse
import os
import struct
import sys


def image_info(data):
    """Return (format, width, height) for a JPEG or PNG."""
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        return ("PNG",) + struct.unpack(">II", data[16:24])
    if data[:2] != b"\xff\xd8":
        raise ValueError("Not a JPEG or PNG file, whatever its name says.")
    at = 2
    while at + 9 <= len(data):
        if data[at] != 0xFF:
            break
        marker = data[at + 1]
        if marker == 0xFF:
            at += 1
            continue
        if marker == 0x01 or 0xD0 <= marker <= 0xD7:
            at += 2
            continue
        size = struct.unpack(">H", data[at + 2:at + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", data[at + 5:at + 9])
            return "JPEG", width, height
        if marker == 0xDA or size < 2:
            break
        at += 2 + size
    raise ValueError("Damaged JPEG: no picture size found.")


def span(text):
    low, _, high = text.partition("-")
    try:
        result = float(low), float(high)
    except ValueError:
        raise argparse.ArgumentTypeError("write a range like 20-50")
    if result[0] > result[1]:
        raise argparse.ArgumentTypeError("the lower number comes first")
    return result


def pair(text):
    try:
        width, height = (float(x) for x in text.lower().split("x"))
        if width <= 0 or height <= 0:
            raise ValueError
    except ValueError:
        raise argparse.ArgumentTypeError("write width x height like 200x230")
    return width, height


def check(size, info, kb=None, px=None, ratio=None, kinds=None):
    kind, width, height = info
    rows = []
    if kinds:
        rows.append((kind in kinds, "format", f"{kind}, wanted {' or '.join(kinds)}"))
    if kb:
        have = size / 1024
        rows.append((kb[0] <= have <= kb[1], "size", f"{have:.1f} KB, wanted {kb[0]:g} to {kb[1]:g} KB"))
    if px:
        rows.append(((width, height) == px, "pixels", f"{width}x{height}, wanted {px[0]:g}x{px[1]:g}"))
    if ratio:
        have, want = width / height, ratio[0] / ratio[1]
        rows.append((abs(have - want) / want <= 0.03, "shape", f"{have:.2f} wide to 1 high, wanted {want:.2f}"))
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file")
    ap.add_argument("--kb", type=span, help="for example 20-50")
    ap.add_argument("--px", type=pair, help="exact pixels, for example 200x230")
    ap.add_argument("--shape", type=pair, help="width x height in cm, for example 3.5x4.5")
    ap.add_argument("--format", choices=["JPEG", "PNG"], action="append")
    a = ap.parse_args(argv)
    if not (a.kb or a.px or a.shape or a.format):
        ap.error("give at least one limit from the notice")
    try:
        with open(a.file, "rb") as handle:
            info = image_info(handle.read())
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    rows = check(os.path.getsize(a.file), info, a.kb, a.px, a.shape, a.format)
    for ok, name, text in rows:
        print(f"{'PASS' if ok else 'FIX '}  {name:7} {text}")
    return 0 if all(row[0] for row in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
