"""World's Worst Alarm Clock: Wake the Cat.

The artwork lives beside this file as art.png: a panicking little alarm
clock blowing a trumpet, shaking a maraca, and brandishing a bucket of
water at a chubby orange cat who is sleeping through all of it, paw over
its eyes, snot bubble intact. No text anywhere in the picture -- the
joke has to land on poses alone.

This program's whole job is to copy that file to /output/entry.png. The
art is deliberately NOT embedded in the source: a base64 blob would make
the entrypoint unreadable and unreviewable, and the grader only needs
the bytes delivered. Standard library only, no image libraries, no
external binaries -- a byte copy needs none of them.
"""

import os
import shutil
import stat
from pathlib import Path

ART = Path(__file__).resolve().parent / "art.png"


def output_dir() -> Path:
    """Resolve where entry.png belongs.

    /output is the grader's mount; OUTPUT_DIR redirects a local run to a
    scratch folder; ./output covers a developer machine with neither.
    """
    env = os.environ.get("OUTPUT_DIR")
    if env:
        return Path(env)
    if Path("/output").is_dir():
        return Path("/output")
    return Path("output")


def check_art() -> None:
    """Sanity-check art.png against the gate before copying it.

    The sealed gate wants a whole PNG (or JPEG) of at most 1 MiB and at
    most 1024x1024. Parsing the PNG signature and IHDR dimensions from
    the raw bytes catches a wrong or oversized file here, at authoring
    time, instead of scoring zero in the grader. No image library is
    needed for eight bytes of signature and two big-endian integers.
    """
    data = ART.read_bytes()
    assert len(data) <= 1_048_576, f"art.png is {len(data)} bytes, gate is 1 MiB"
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "art.png is not a PNG"
    assert data[12:16] == b"IHDR", "art.png has no IHDR chunk"
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    assert 0 < width <= 1024 and 0 < height <= 1024, f"art.png is {width}x{height}"


def main() -> None:
    check_art()
    target_dir = output_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "entry.png"
    shutil.copyfile(ART, target)
    # World-readable so the grader's user can read it; chmod the file
    # only, never the output directory (a root-owned mount there).
    os.chmod(target, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)


if __name__ == "__main__":
    main()
