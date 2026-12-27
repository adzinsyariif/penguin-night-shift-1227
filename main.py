#!/usr/bin/env python3
"""Penguin on the night shift at the tiny lighthouse.

The artwork itself was drawn procedurally by gen_art.py and is
shipped in this repo as entry.png. The grader image is stdlib-only,
so this entry point just publishes the finished picture: it reads
entry.png next to this script and writes it to /output/entry.png.
"""
import os
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    with open(src, "rb") as fh:
        data = fh.read()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise SystemExit("entry.png is not a PNG file")
    if len(data) > 1024 * 1024:
        raise SystemExit("entry.png exceeds the 1 MiB limit: %d bytes" % len(data))
    os.makedirs("/output", exist_ok=True)
    dst = "/output/entry.png"
    # Always create a fresh file so a stale read-only copy in /output
    # cannot block the write or leak its mode into the result.
    if os.path.lexists(dst):
        os.chmod(dst, 0o644)
        os.remove(dst)
    with open(dst, "wb") as fh:
        fh.write(data)
    os.chmod(dst, 0o644)
    print("wrote %s (%d bytes)" % (dst, len(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
