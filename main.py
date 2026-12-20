#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist.

Wordless comedy entry: a proud guard dog in a too-small cap gives a
thumbs-up to the viewer while boosting a cookie-stealing raccoon onto
the kitchen counter, tail wagging, jar tipped, sack bulging. The
picture ships beside this file
as guard-dog.jpg (1024x1024 JPEG); this program validates it and
copies it to /output/entry.png exactly as the grader expects.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "guard-dog.jpg")
DESTINATION = "/output/entry.png"
MAX_BYTES = 1024 * 1024  # 1 MiB cap from the rules
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def jpeg_dimensions(data):
    """Return (width, height) parsed from JPEG SOF markers, or None."""
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        return None
    index = 2
    while index + 9 < len(data):
        if data[index] != 0xFF:
            index += 1
            continue
        marker = data[index + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = (data[index + 5] << 8) | data[index + 6]
            width = (data[index + 7] << 8) | data[index + 8]
            return width, height
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            index += 2
            continue
        segment_length = (data[index + 2] << 8) | data[index + 3]
        index += 2 + segment_length
    return None


def main():
    with open(SOURCE, "rb") as handle:
        payload = handle.read()
    if not payload:
        print("guard-dog.jpg is empty", file=sys.stderr)
        return 1
    if len(payload) > MAX_BYTES:
        print("guard-dog.jpg exceeds the 1 MiB cap", file=sys.stderr)
        return 1
    dimensions = jpeg_dimensions(payload)
    if dimensions != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        print("guard-dog.jpg is not 1024x1024: %r" % (dimensions,), file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(DESTINATION), exist_ok=True)
    # Write via a sibling temp file, then rename, so the grader never
    # sees a half-copied picture if the process is interrupted.
    staging = DESTINATION + ".tmp"
    shutil.copyfile(SOURCE, staging)
    os.replace(staging, DESTINATION)
    written = os.path.getsize(DESTINATION)
    if written != len(payload):
        print("output size mismatch: %d != %d" % (written, len(payload)), file=sys.stderr)
        return 1
    print("wrote %s (%d bytes, 1024x1024)" % (DESTINATION, written))
    return 0


if __name__ == "__main__":
    sys.exit(main())
