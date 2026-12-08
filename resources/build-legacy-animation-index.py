#!/usr/bin/env python3
"""Build a CTHG animation index that preserves legacy numeric animation IDs.

The resulting file contains one transparent placeholder animation for each
legacy ID. Load it first in the standalone pack's Graphics/file_mapping.txt.
Real animations can progressively replace individual placeholders while all
existing Lua numeric references continue to resolve.

Run from the repository root:
    python3 resources/build-legacy-animation-index.py
"""

from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = (
    ROOT / "resources" / "standalone-pack" / "Graphics" / "build"
    / "legacy-animation-index.cthg"
)

LEGACY_ANIMATION_COUNT = 5192
TILE_SIZE = 32
MISSING = 0xFFFFFFFF


def u16(value):
    return struct.pack("<H", value)


def u32(value):
    return struct.pack("<I", value)


def i16(value):
    return struct.pack("<h", value)


def make_frame():
    # One element referencing the single fully transparent placeholder sprite.
    element = u32(0) + i16(0) + i16(0) + bytes((0, 0)) + u16(0)
    return b"FR" + u16(0) + u16(1) + element


def make_animation(index):
    name = f"gpt_legacy_{index:05d}".encode("ascii")
    return (
        b"CA" + u16(TILE_SIZE) + u32(1)
        + bytes((len(name),)) + name
        + u32(index) + u32(MISSING) + u32(MISSING) + u32(MISSING)
    )


def build():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    # CTHG RGBA run type 2 means one fully transparent pixel.
    sprite_data = bytes((0x81,))
    sprite_block = (
        b"SP" + u16(1) + u16(1) + u32(len(sprite_data)) + sprite_data
    )

    frame_blocks = [make_frame() for _ in range(LEGACY_ANIMATION_COUNT)]
    animation_blocks = [
        make_animation(index) for index in range(LEGACY_ANIMATION_COUNT)
    ]

    header = (
        b"CTHG" + bytes((1, 2))
        + u32(LEGACY_ANIMATION_COUNT)
        + u32(LEGACY_ANIMATION_COUNT)
        + u32(LEGACY_ANIMATION_COUNT)
        + u32(1)
        + u32(len(sprite_data))
    )

    payload = (
        header + sprite_block
        + b"".join(frame_blocks)
        + b"".join(animation_blocks)
    )
    OUTPUT.write_bytes(payload)

    print(f"Wrote {OUTPUT} ({len(payload)} bytes)")
    print(f"Legacy animation IDs preserved: 0-{LEGACY_ANIMATION_COUNT - 1}")
    print("Placeholder sprite: 1x1 transparent RGBA")


if __name__ == "__main__":
    build()
