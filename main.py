"""One picture: a dog that definitely did not touch the cushion.

Picking the picture
-------------------
I generated three square candidates in different styles -- a
photorealistic living room, a warm editorial illustration, and a flat
picture-book version -- and compared them on the things this contest
rewards: whether the joke lands in one glance, whether the dog's face
sells innocent denial, whether the wreckage is unmistakable, and
whether anything in the frame competes with the gag.

The photorealistic one was funny but busy, full of plants, lamps and
side tables. The flat one had a nice paw-on-the-cushion pose, but the
dog looked merely pleased with itself. The winner is the warm
illustration: a golden retriever sits bolt upright on a patterned rug
in front of a rust-orange sofa, chin lifted, eyes sliding sideways
toward the ceiling as if the whole scene has nothing to do with it.
A tuft of white stuffing sits right on its nose, more flecks dot its
coat and paws, the sofa seat beside it is torn open with fluff
spilling out, and a burst cushion lies gutted on the rug at its feet.
Culprit, evidence and denial are all in one glance, with no words.

What this program does
----------------------
It copies the bundled ``assets/entry.png`` (1024x1024 PNG, under
1 MiB) to ``/output/entry.png`` unchanged. Set ``ENTRY_OUTPUT`` to
write somewhere else when testing locally.
"""

import os
import shutil
import struct
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
SIZE_LIMIT = 1024 * 1024
WANTED = (1024, 1024)


def read_checked_png(path):
    """Return the bytes of a PNG that satisfies the contest gate."""
    blob = path.read_bytes()
    if len(blob) > SIZE_LIMIT:
        raise ValueError(f"{path.name} is {len(blob)} bytes, over the 1 MiB gate")
    if len(blob) < 45 or not blob.startswith(PNG_SIGNATURE):
        raise ValueError(f"{path.name} is not a whole PNG file")
    # The first chunk is IHDR: a 4-byte length (always 13), the type,
    # then width and height as big-endian 32-bit integers.
    if struct.unpack(">I", blob[8:12])[0] != 13 or blob[12:16] != b"IHDR":
        raise ValueError(f"{path.name} has no well-formed IHDR chunk first")
    width, height = struct.unpack(">II", blob[16:24])
    if (width, height) != WANTED:
        raise ValueError(f"{path.name} is {width}x{height}, wanted 1024x1024")
    if not blob.endswith(b"IEND\xaeB`\x82"):
        raise ValueError(f"{path.name} is missing its closing IEND chunk")
    return blob


def main():
    repo = Path(__file__).resolve().parent
    source = repo / "assets" / "entry.png"
    target = Path(os.environ.get("ENTRY_OUTPUT", "/output/entry.png"))
    expected = read_checked_png(source)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    if target.read_bytes() != expected:
        raise RuntimeError("the written picture differs from the bundled one")
    print(f"wrote {target} ({len(expected)} bytes, 1024x1024 PNG)")


if __name__ == "__main__":
    main()
