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

from PIL import Image, ImageDraw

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


def make_frame(sprite_index=0, y_offset=-76):
    # One element referencing a sprite in the shared CTHG sprite table.
    element = u32(sprite_index) + i16(-32) + i16(y_offset) + bytes((0, 0)) + u16(0)
    return b"FR" + u16(0) + u16(1) + element


def make_animation(index):
    name = f"gpt_legacy_{index:05d}".encode("ascii")
    return (
        b"CA" + u16(TILE_SIZE) + u32(1)
        + bytes((len(name),)) + name
        + u32(index) + u32(MISSING) + u32(MISSING) + u32(MISSING)
    )


def encode_rgba_sprite(image):
    pixels = list(image.convert("RGBA").getdata())
    encoded = bytearray()
    index = 0
    while index < len(pixels):
        alpha = pixels[index][3]
        run_type = 2 if alpha == 0 else 0
        run = 1
        while index + run < len(pixels) and run < 63:
            next_alpha = pixels[index + run][3]
            if (run_type == 2 and next_alpha == 0) or (run_type == 0 and next_alpha == 255):
                run += 1
            else:
                break
        encoded.append((run_type << 6) | run)
        if run_type == 0:
            for red, green, blue, _ in pixels[index:index + run]:
                encoded.extend((red, green, blue))
        index += run
    return bytes(encoded)


def make_door_sprite(orientation, half):
    image = Image.new("RGBA", (64, 80), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    if half in ("left", "right"):
        # Entrance doors are two adjacent objects. Each animation must draw
        # one half-tile leaf; drawing a full portal for each object creates
        # two complete door frames side by side (as seen in the map test).
        left, right = 16, 48
        top, bottom = (10, 78) if orientation == "north" else (8, 77)
        draw.rectangle((left, top, right, bottom), fill=(54, 43, 35, 255),
                       outline=(25, 29, 34, 255), width=3)
        draw.rectangle((left + 4, top + 5, right - 4, bottom - 4),
                       fill=(119, 78, 45, 255),
                       outline=(207, 165, 105, 255), width=2)
        draw.rectangle((left + 7, top + 9, right - 7, bottom - 8),
                       fill=(143, 94, 52, 255),
                       outline=(69, 48, 34, 255), width=1)
        draw.line((left + 8, top + 17, right - 8, top + 17),
                  fill=(224, 188, 130, 255), width=2)
        handle_x = right - 9 if half == "left" else left + 9
        draw.ellipse((handle_x - 2, (top + bottom) // 2,
                      handle_x + 2, (top + bottom) // 2 + 4),
                     fill=(235, 205, 115, 255))
    else:
        # A regular room door is a single, full-width leaf.
        if orientation == "north":
            frame = (8, 10, 55, 78)
        else:
            frame = (13, 8, 50, 77)
        left, top, right, bottom = frame
        draw.rectangle(frame, fill=(54, 43, 35, 255),
                       outline=(25, 29, 34, 255), width=3)
        draw.rectangle((left + 5, top + 5, right - 5, bottom - 4),
                       fill=(119, 78, 45, 255),
                       outline=(207, 165, 105, 255), width=2)
        draw.rectangle((left + 8, top + 9, right - 8, bottom - 8),
                       fill=(143, 94, 52, 255),
                       outline=(69, 48, 34, 255), width=1)
        draw.line((left + 12, top + 18, right - 12, top + 18),
                  fill=(207, 165, 105, 255), width=2)
        draw.ellipse((right - 14, (top + bottom) // 2,
                      right - 10, (top + bottom) // 2 + 4),
                     fill=(235, 205, 115, 255))
    return image

def build():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    # Sprite zero is the shared transparent placeholder. The six door
    # animation IDs below receive original placeholder artwork so entrances
    # remain visible while the rest of the legacy index stays reserved.
    sprite_images = [Image.new("RGBA", (1, 1), (0, 0, 0, 0))]
    door_specs = {
        104: ("north", "single"),
        106: ("west", "single"),
        308: ("north", "right"),
        312: ("west", "right"),
        316: ("north", "left"),
        318: ("west", "left"),
    }
    door_sprite_ids = {}
    for animation_id, (orientation, half) in door_specs.items():
        door_sprite_ids[animation_id] = len(sprite_images)
        sprite_images.append(make_door_sprite(orientation, half))

    sprite_blocks = []
    sprite_data_total = 0
    for image in sprite_images:
        sprite_data = encode_rgba_sprite(image)
        sprite_data_total += len(sprite_data)
        sprite_blocks.append(
            b"SP" + u16(image.width) + u16(image.height)
            + u32(len(sprite_data)) + sprite_data
        )

    frame_blocks = [
        make_frame(door_sprite_ids[index], -92 if index in (316, 318) else -76) if index in door_sprite_ids else make_frame()
        for index in range(LEGACY_ANIMATION_COUNT)
    ]
    animation_blocks = [
        make_animation(index) for index in range(LEGACY_ANIMATION_COUNT)
    ]

    header = (
        b"CTHG" + bytes((1, 2))
        + u32(LEGACY_ANIMATION_COUNT)
        + u32(LEGACY_ANIMATION_COUNT)
        + u32(LEGACY_ANIMATION_COUNT)
        + u32(len(sprite_blocks))
        + u32(sprite_data_total)
    )

    payload = (
        header + b"".join(sprite_blocks)
        + b"".join(frame_blocks)
        + b"".join(animation_blocks)
    )
    OUTPUT.write_bytes(payload)

    print(f"Wrote {OUTPUT} ({len(payload)} bytes)")
    print(f"Legacy animation IDs preserved: 0-{LEGACY_ANIMATION_COUNT - 1}")
    print("Placeholder sprite: 1x1 transparent RGBA")
    print("Visible door placeholders: animations 104, 106, 308, 312, 316, 318")


if __name__ == "__main__":
    build()
