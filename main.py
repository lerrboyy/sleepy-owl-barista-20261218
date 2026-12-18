#!/usr/bin/env python3
"""Sleepy Owl Barista entry: validates artwork.jpg and writes it to entry.png.

The gate wants a whole PNG or JPEG, exactly 1024x1024, at most 1 MiB, at
/output/entry.png. This program ships the finished illustration as
artwork.jpg, checks it really is a 1024x1024 JPEG within the size cap, and
copies it atomically to the output path with mode 0644.
"""

import hashlib
import os
import struct
import sys
import tempfile

MAX_BYTES = 1024 * 1024
WIDTH = 1024
HEIGHT = 1024


def jpeg_dimensions(data):
    """Return (width, height) from the first JPEG SOF segment, or None."""
    if len(data) < 4 or data[0:2] != b"\xff\xd8":
        return None
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            return None
        marker = data[pos + 1]
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        length = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        if length < 2 or pos + 2 + length > len(data):
            return None
        if marker in (0xC0, 0xC1, 0xC2):
            if length < 7:
                return None
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        if marker == 0xDA:  # start of scan: no SOF before image data
            return None
        pos += 2 + length
    return None


def validate(data):
    if not data:
        raise ValueError("artwork.jpg is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(f"artwork.jpg is {len(data)} bytes, over the 1 MiB cap")
    if data[0:2] != b"\xff\xd8":
        raise ValueError("artwork.jpg does not start with the JPEG SOI marker")
    if data[-2:] != b"\xff\xd9":
        raise ValueError("artwork.jpg does not end with the JPEG EOI marker")
    # Exactly one EOI, at the very end: no trailing payload after the image.
    if data.count(b"\xff\xd9") != 1:
        raise ValueError("artwork.jpg has extra EOI markers / trailing data")
    dims = jpeg_dimensions(data)
    if dims is None:
        raise ValueError("could not read JPEG dimensions from a SOF segment")
    if dims != (WIDTH, HEIGHT):
        raise ValueError(f"artwork.jpg is {dims[0]}x{dims[1]}, need {WIDTH}x{HEIGHT}")
    # A whole JPEG also carries quantization + Huffman tables and a scan.
    for marker, name in ((0xDB, "DQT"), (0xC4, "DHT"), (0xDA, "SOS")):
        if bytes((0xFF, marker)) not in data:
            raise ValueError(f"artwork.jpg is missing its {name} segment")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "artwork.jpg")
    with open(source, "rb") as fh:
        data = fh.read()
    validate(data)

    out_dir = os.environ.get("OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")

    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise

    with open(target, "rb") as fh:
        written = fh.read()
    mode = os.stat(target).st_mode & 0o777
    if written != data:
        raise RuntimeError("read-back of entry.png does not match artwork.jpg")
    if mode != 0o644:
        raise RuntimeError(f"entry.png mode is {oct(mode)}, need 0o644")
    digest = hashlib.sha256(written).hexdigest()
    print(f"wrote {target}: {len(written)} bytes, mode {oct(mode)}, sha256 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
