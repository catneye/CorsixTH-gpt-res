#!/usr/bin/env python3
"""Generate placeholder Data/QData resources for the standalone CorsixTH pack.

Run after build-standalone-vblk.py:

    python3 resources/build-standalone-static-placeholders.py

The generated graphics are deliberately schematic. They make the resource
pipeline self-contained enough for an initial launch test; they are not final
artwork. Requires Pillow and Lua 5.1 (set LUA=lua5.1 if needed).
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "resources" / "standalone-pack"
SOURCE_DIR = PACK / "source" / "static"
DATA_DIR = PACK / "Data"
QDATA_DIR = PACK / "QData"
MKSHEET = ROOT / "CorsixTH-src" / "CorsixTH" / "Bitmap" / "mksheet.lua"

# Reuse the exact palette/index contract from the VBlk placeholder builder.
vblk = runpy.run_path(
    str(ROOT / "resources" / "build-standalone-vblk.py"),
    run_name="standalone_vblk_palette",
)
PALETTE = vblk["PALETTE"]
COLOR_INDEX = vblk["COLOR_INDEX"]
install_palettes = vblk["install_palettes"]

DATA_SHEETS = {
    "MPointer": 16,
    "Panel02V": 32,
    "PullDV": 32,
    "Watch01V": 16,
    "Money01V": 16,
}
QDATA_SHEETS = {
    "SPointer": 16,
    "Award03V": 32,
    "Bank02V": 32,
    "DrugN02V": 32,
    "Fax02V": 32,
    "Graph02V": 32,
    "Lettr02V": 32,
    "Pol02V": 32,
    "Rep02V": 32,
    "Res02V": 32,
    "Staff02V": 32,
    "Town02V": 32,
    "Req00V": 32,
    "Req01V": 32,
    "Req02V": 32,
    "Req03V": 32,
    "Req04V": 32,
    "Req05V": 32,
    "Req06V": 32,
    "Req09V": 32,
    "Req10V": 32,
    "Req11V": 32,
    "Req12V": 32,
    "Req13V": 32,
}
RAW_IMAGES = [
    "Face01V", "Fax01V", "Load01V", "Award01V", "Award02V",
    "Bank01V", "DrugN01V", "Graph01V", "Pol01V", "Rep01V",
    "Res01V", "Staff01V", "Stat01V", "Town01V",
]
SHEET_SPRITE_COUNT = 512
PALETTE_NAMES = [
    "Area01V", "Award01V", "Award02V", "Bid01V", "Brief01V",
    "Cred01V", "Fame01V", "Fax01V", "Load01V", "Main01M",
    "Pref01V", "Score01V", "Bank01V", "DrugN01V", "Graph01V",
    "Pol01V", "Rep01V", "Res01V", "Staff01V", "Stat01V",
    "Title01V", "Town01V",
]

def idx(name: str) -> int:
    return COLOR_INDEX[name]


def flat_palette() -> list[int]:
    return [component for rgb in PALETTE for component in rgb]


def make_icon(number: int, size: int, family: int) -> Image.Image:
    image = Image.new("P", (size, size), 255)
    image.putpalette(flat_palette())
    draw = ImageDraw.Draw(image)
    margin = 1 if size <= 16 else 2
    colors = [
        "grass", "concrete", "asphalt", "water", "wall", "wood",
        "hedge", "window", "flower_red", "flower_yellow",
    ]
    fill = idx(colors[(number + family) % len(colors)])
    outline = idx("outline")
    draw.rounded_rectangle(
        (margin, margin, size - margin - 1, size - margin - 1),
        radius=max(1, size // 8),
        fill=fill,
        outline=outline,
        width=1,
    )
    center = size // 2
    symbol = number % 8
    bright = idx("highlight")
    dark = idx("black")
    if symbol == 0:
        draw.ellipse((center - 3, center - 3, center + 3, center + 3),
                     fill=bright, outline=dark)
    elif symbol == 1:
        draw.line((center, margin + 2, center, size - margin - 3),
                  fill=bright, width=2)
        draw.line((margin + 2, center, size - margin - 3, center),
                  fill=bright, width=2)
    elif symbol == 2:
        draw.rectangle((center - 4, center - 4, center + 4, center + 4),
                       outline=bright, width=2)
    elif symbol == 3:
        draw.polygon(
            [(center, center - 5), (center + 5, center + 4),
             (center - 5, center + 4)],
            fill=bright,
        )
    elif symbol == 4:
        draw.line((center - 5, center, center + 5, center),
                  fill=bright, width=2)
        draw.line((center, center - 5, center, center + 5),
                  fill=bright, width=2)
    elif symbol == 5:
        draw.ellipse((center - 5, center - 3, center + 5, center + 3),
                     outline=bright, width=2)
    elif symbol == 6:
        draw.line((center - 4, center - 4, center + 4, center + 4),
                  fill=bright, width=2)
        draw.line((center - 4, center + 4, center + 4, center - 4),
                  fill=bright, width=2)
    else:
        for x, y in ((center - 3, center - 3), (center + 3, center - 3),
                     (center - 3, center + 3), (center + 3, center + 3)):
            draw.point((x, y), fill=bright)

    if size >= 32:
        try:
            font = ImageFont.load_default()
            draw.text((2, size - 10), str(number), fill=bright, font=font)
        except Exception:
            pass
    return image


def make_cursor(number: int, size: int) -> Image.Image:
    image = Image.new("P", (size, size), 255)
    image.putpalette(flat_palette())
    draw = ImageDraw.Draw(image)
    points = [(2, 1), (2, size - 3), (6, size - 7), (9, size - 2),
              (12, size - 4), (9, size - 9), (size - 2, size - 9)]
    draw.polygon(points, fill=idx("highlight"), outline=idx("black"))
    draw.line((3, 3, 3, size - 5), fill=idx("outline"))
    if number % 3 == 1:
        draw.ellipse((size - 8, 2, size - 2, 8),
                     fill=idx("flower_yellow"), outline=idx("black"))
    elif number % 3 == 2:
        draw.rectangle((size - 8, 2, size - 2, 8),
                       fill=idx("flower_red"), outline=idx("black"))
    return image


def generate_icons() -> None:
    icon_dir = SOURCE_DIR / "icons32"
    cursor_dir = SOURCE_DIR / "icons16"
    icon_dir.mkdir(parents=True, exist_ok=True)
    cursor_dir.mkdir(parents=True, exist_ok=True)
    for number in range(1, SHEET_SPRITE_COUNT):
        make_icon(number, 32, number // 16).save(
            icon_dir / f"icon_{number:03d}.bmp", format="BMP"
        )
        make_cursor(number, 16).save(
            cursor_dir / f"cursor_{number:03d}.bmp", format="BMP"
        )


def write_sheet_spec(name: str, size: int, output_dir: str) -> Path:
    icon_folder = "icons16" if size == 16 else "icons32"
    prefix = "cursor" if size == 16 else "icon"
    entries = ["    [0] = false,"]
    for number in range(1, SHEET_SPRITE_COUNT):
        entries.append(
            f'    [{number}] = "{icon_folder}/{prefix}_{number:03d}.bmp",'
        )
    spec = """local SPEC = {
  sprites = {
""" + "\n".join(entries) + f"""
  }},
  palette = "from bitmap",
  complex = true,
  rnc = false,
  output_tab = "../../{output_dir}/{name}.tab",
  output_dat = "../../{output_dir}/{name}.dat",
}}
return SPEC
"""
    spec_path = SOURCE_DIR / f"{name}.spec"
    spec_path.write_text(spec, encoding="utf-8")
    return spec_path


def generate_raw_background(name: str) -> Image.Image:
    width, height = 640, 480
    image = Image.new("P", (width, height), idx("concrete"))
    image.putpalette(flat_palette())
    draw = ImageDraw.Draw(image)
    family = sum(name.encode("ascii")) % 10
    colors = [
        "window", "wall", "water", "grass", "concrete",
        "wood", "asphalt", "hedge", "wall_light", "stone",
    ]
    primary = idx(colors[family])
    secondary = idx(colors[(family + 3) % len(colors)])
    for y in range(height):
        if y % 64 < 32:
            draw.line((0, y, width - 1, y), fill=primary)
        else:
            draw.line((0, y, width - 1, y), fill=secondary)
    draw.rectangle((24, 24, width - 25, height - 25),
                   outline=idx("outline"), width=5)
    draw.rectangle((34, 34, width - 35, height - 35),
                   outline=idx("highlight"), width=2)
    for x in range(64, width - 40, 64):
        draw.line((x, 48, x, height - 48), fill=idx("outline"))
    for y in range(80, height - 40, 64):
        draw.line((48, y, width - 48, y), fill=idx("outline"))
    # Broad panels make each background visibly distinct without copying TH art.
    draw.rectangle((80, 90, 560, 390), fill=idx("concrete"), outline=idx("outline"), width=3)
    draw.rectangle((92, 102, 548, 378), outline=primary, width=4)
    for row in range(5):
        y = 130 + row * 42
        draw.line((120, y, 520, y), fill=secondary, width=2)
    return image


def generate_face_atlas() -> Image.Image:
    width, height = 65, 1350
    image = Image.new("P", (width, height), 255)
    image.putpalette(flat_palette())
    draw = ImageDraw.Draw(image)
    skin = [idx("wall_light"), idx("concrete_light"), idx("flower_yellow"),
            idx("wall"), idx("wood_light")]
    hair = [idx("wood_dark"), idx("black"), idx("hedge_dark"),
            idx("asphalt_dark"), idx("wood")]
    for face in range(27):
        top = face * 50
        tone = skin[face % len(skin)]
        hair_tone = hair[(face * 3) % len(hair)]
        draw.ellipse((17, top + 4, 48, top + 45), fill=tone, outline=idx("outline"))
        draw.pieslice((15, top + 1, 50, top + 28), 180, 360,
                      fill=hair_tone, outline=idx("outline"))
        eye_y = top + 22
        draw.point((26, eye_y), fill=idx("black"))
        draw.point((39, eye_y), fill=idx("black"))
        draw.line((30, top + 31, 33, top + 34), fill=idx("wood_dark"))
        draw.arc((27, top + 31, 40, top + 41), 10, 160, fill=idx("wood_dark"))
        draw.rectangle((27, top + 44, 38, top + 49), fill=idx("window"))
    return image


def write_raw_images() -> None:
    raw_dir = SOURCE_DIR / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    for name in RAW_IMAGES:
        image = generate_face_atlas() if name == "Face01V" else generate_raw_background(name)
        image.save(raw_dir / f"{name}.bmp", format="BMP")
        (QDATA_DIR / f"{name}.dat").write_bytes(image.tobytes())


def main() -> None:
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    QDATA_DIR.mkdir(parents=True, exist_ok=True)

    # Recreate palette files only if the VBlk build has not created them yet.
    if not (DATA_DIR / "MPalette.dat").is_file():
        install_palettes()
    palette_data = (DATA_DIR / "MPalette.dat").read_bytes()
    if len(palette_data) != 768:
        raise RuntimeError("Data/MPalette.dat must contain 768 palette bytes")
    if palette_data != vblk["make_palette_bytes"]():
        raise RuntimeError("MPalette.dat differs from the placeholder palette used by this builder")
    for name in PALETTE_NAMES:
        path = QDATA_DIR / f"{name}.pal"
        if path.is_file() and path.read_bytes() != palette_data:
            raise RuntimeError(f"{path} differs from Data/MPalette.dat")
        if not path.is_file():
            path.write_bytes(palette_data)

    generate_icons()
    write_raw_images()

    # GHOST1 is a 256-byte lookup table per ghost palette. The current game
    # path requests palette index 6, so provide seven complete identity maps.
    ghost_map = bytes(range(256))
    (QDATA_DIR / "Ghost1.dat").write_bytes(ghost_map * 7)

    lua = os.environ.get("LUA")
    if not lua:
        lua = shutil.which("lua") or shutil.which("lua5.1") or shutil.which("luajit")
    if not lua:
        raise RuntimeError("Lua interpreter not found. Set LUA to its executable path.")
    if not MKSHEET.is_file():
        raise RuntimeError(f"mksheet.lua not found: {MKSHEET}")

    generated = []
    for name, size in {**DATA_SHEETS, **QDATA_SHEETS}.items():
        output_dir = "Data" if name in DATA_SHEETS else "QData"
        spec_path = write_sheet_spec(name, size, output_dir)
        # mksheet.lua only defines makeSheet(); load it and invoke it
        # explicitly. Its helper modules live beside the script.
        bitmap_dir = MKSHEET.parent
        lua_command = (
            "package.path = " + json.dumps(str(bitmap_dir / "?.lua") + ";") + " .. package.path; "
            "dofile(" + json.dumps(str(MKSHEET)) + "); "
            "makeSheet(" + json.dumps(str(spec_path)) + ")"
        )
        subprocess.run([lua, "-e", lua_command], cwd=SOURCE_DIR, check=True)
        generated.append(name)

    missing = []
    for name in DATA_SHEETS:
        for extension in (".dat", ".tab"):
            if not (DATA_DIR / (name + extension)).is_file():
                missing.append(str(DATA_DIR / (name + extension)))
    for name in QDATA_SHEETS:
        for extension in (".dat", ".tab"):
            if not (QDATA_DIR / (name + extension)).is_file():
                missing.append(str(QDATA_DIR / (name + extension)))
    for name in RAW_IMAGES:
        if not (QDATA_DIR / (name + ".dat")).is_file():
            missing.append(str(QDATA_DIR / (name + ".dat")))
    if not (QDATA_DIR / "Ghost1.dat").is_file():
        missing.append(str(QDATA_DIR / "Ghost1.dat"))
    if missing:
        raise RuntimeError("Missing generated resources:\n" + "\n".join(missing))

    print(f"Generated {len(generated)} static sprite sheets with {SHEET_SPRITE_COUNT} entries each.")
    print(f"Generated {len(RAW_IMAGES)} raw QData images and GHOST1.")
    print("All generated DAT/TAB sheets use complex encoding and RNC is disabled.")


if __name__ == "__main__":
    main()
