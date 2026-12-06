#!/usr/bin/env python3
"""Sum up 5 December's world news in one image — make.fun entry program.

The entry is a newspaper front page for Saturday 5 December 2026: the
lead story is the Russian missile barrage on Ukraine (at least 12
killed, Kyiv and a Dnipro dam hit), with four more of the day's biggest
stories below it — the Fort Hood shooter's execution, the end of the
Reko Diq mine siege in Pakistan, the F-16 down near the Strait of
Hormuz, and the Fujian tunnel fire that killed 26 in China. The
headlines were checked against the day's reporting before the image
was drawn, so the picture itself carries the news: the judge has no
news feed and reads only what the image shows.

The program copies the image shipped beside it (entry.png) to the
grader's output directory as /output/entry.png, byte for byte, so the
two runs the grader does write the same bytes.

Grader contract (verified from the competition kit's starter main.ts
and competition.yaml):
- harness: program/v1
- entrypoint: python3 -P -s /bot/main.py, python3.13, no network,
  1 CPU / 512 MB / 60 s wall time, exit code must be 0
- the program runs with an empty writable /output (env
  MAKEFUN_OUTPUT_DIR=/output) and a read-only copy of the repo at /bot
- every file left in /output must be readable by any user (mode 0644)
- the gate takes a whole PNG or JPEG of at most 1 MiB and at most
  1024 by 1024 pixels: entry.png is 683x1024, 902,665 bytes, inside
  both caps (verified locally before submitting)
"""

import hashlib
import os
import shutil
import stat
import struct
import sys

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def png_size(path: str) -> tuple[int, int]:
    with open(path, "rb") as f:
        head = f.read(33)
    if len(head) < 33 or head[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    if head[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    width, height = png_size(src)
    size = os.path.getsize(src)
    if size > MAX_BYTES:
        print("entry.png is %d bytes (max %d)" % (size, MAX_BYTES), file=sys.stderr)
        return 1
    if width > MAX_WIDTH or height > MAX_HEIGHT:
        print(
            "entry.png is %dx%d pixels (max %dx%d)" % (width, height, MAX_WIDTH, MAX_HEIGHT),
            file=sys.stderr,
        )
        return 1

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    dest = os.path.join(output_dir, "entry.png")
    shutil.copyfile(src, dest)
    # The grader runs the entry twice and the two runs must write the
    # same bytes: prove the copy is byte-identical to the shipped image.
    with open(src, "rb") as f:
        src_hash = hashlib.sha256(f.read()).hexdigest()
    with open(dest, "rb") as f:
        dest_hash = hashlib.sha256(f.read()).hexdigest()
    if src_hash != dest_hash:
        print("copied entry.png does not match the shipped image", file=sys.stderr)
        return 1
    os.chmod(dest, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    print("wrote %s (%dx%d, %d bytes)" % (dest, width, height, size))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
