#!/usr/bin/env python3
"""Generate the first standalone VBlk-0 sheet and shared 6-bit palettes.

This is deliberately simple placeholder art. It preserves the map editor's
active VBlk sprite indices 0..210 while replacing every pixel with original
placeholder artwork. Run from the repository root:

    python3 resources/build-standalone-vblk.py

Requirements: Pillow and a Lua interpreter. Set LUA=lua5.1 if needed.
"""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path
import shutil
import subprocess

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
INDEX_CSV = ROOT / "docs" / "map-block-sprite-index.csv"
PACK = ROOT / "resources" / "standalone-pack"
SOURCE_DIR = PACK / "source" / "vblk"
DATA_DIR = PACK / "Data"
QDATA_DIR = PACK / "QData"
MKSHEET = ROOT / "CorsixTH-src" / "CorsixTH" / "Bitmap" / "mksheet.lua"

MAX_SPRITE_ID = 210
TILE_WIDTH = 32
TILE_HEIGHT = 16
TRANSPARENT = 255

# RGB palette. Index 255 is magenta, which CorsixTH maps to transparency.
COLORS = {
    "black": (18, 20, 20),
    "grass_dark": (35, 83, 39),
    "grass": (55, 125, 53),
    "grass_light": (91, 158, 70),
    "concrete_dark": (112, 116, 112),
    "concrete": (151, 154, 147),
    "concrete_light": (190, 191, 181),
    "asphalt_dark": (42, 46, 49),
    "asphalt": (66, 70, 72),
    "road_yellow": (230, 190, 55),
    "road_white": (230, 230, 218),
    "water_dark": (18, 75, 111),
    "water": (34, 128, 169),
    "water_light": (90, 180, 198),
    "wall_shadow": (96, 68, 46),
    "wall": (166, 127, 87),
    "wall_light": (211, 177, 130),
    "window": (75, 151, 188),
    "window_light": (153, 213, 224),
    "wood_dark": (72, 43, 26),
    "wood": (132, 82, 43),
    "wood_light": (190, 137, 75),
    "hedge_dark": (21, 65, 29),
    "hedge": (43, 111, 42),
    "hedge_light": (81, 151, 56),
    "leaf": (108, 173, 68),
    "flower_red": (198, 59, 67),
    "flower_yellow": (239, 199, 61),
    "stone": (126, 128, 120),
    "marble": (194, 194, 184),
    "crack": (88, 88, 82),
    "highlight": (241, 235, 211),
    "outline": (36, 39, 37),
}

COLOR_INDEX = {name: index + 1 for index, name in enumerate(COLORS)}
PALETTE = [(0, 0, 0)] * 256
for name, rgb in COLORS.items():
    PALETTE[COLOR_INDEX[name]] = rgb
for index in range(1 + len(COLORS), 255):
    shade = 32 + ((index * 37) % 192)
    PALETTE[index] = (shade, shade, shade)
PALETTE[TRANSPARENT] = (255, 0, 255)


def color(name: str) -> int:
    return COLOR_INDEX[name]


def make_palette_bytes() -> bytes:
    values = bytearray()
    for red, green, blue in PALETTE:
        # MPalette/QData palette files use 6-bit VGA components.
        values.extend((
            round(red * 63 / 255),
            round(green * 63 / 255),
            round(blue * 63 / 255),
        ))
    return bytes(values)


def install_palettes() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    QDATA_DIR.mkdir(parents=True, exist_ok=True)
    palette_data = make_palette_bytes()
    (DATA_DIR / "MPalette.dat").write_bytes(palette_data)

    palette_names = [
        "Area01V", "Award01V", "Award02V", "Bid01V", "Brief01V",
        "Cred01V", "Fame01V", "Fax01V", "Load01V", "Main01M",
        "Pref01V", "Score01V", "Bank01V", "DrugN01V", "Graph01V",
        "Pol01V", "Rep01V", "Res01V", "Staff01V", "Stat01V",
        "Title01V", "Town01V",
    ]
    for name in palette_names:
        (QDATA_DIR / (name + ".pal")).write_bytes(palette_data)


def new_tile(width: int, height: int) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = Image.new("P", (width, height), TRANSPARENT)
    flat_palette = []
    for rgb in PALETTE:
        flat_palette.extend(rgb)
    image.putpalette(flat_palette)
    return image, ImageDraw.Draw(image)


def draw_diamond(draw: ImageDraw.ImageDraw, y: int, fill: int, outline: int) -> None:
    points = [(16, y), (31, y + 8), (16, y + 15), (0, y + 8)]
    draw.polygon(points, fill=fill)
    draw.line(points + [points[0]], fill=outline, width=1)


def draw_floor(image: Image.Image, draw: ImageDraw.ImageDraw, fill: int, detail: int, style: str) -> None:
    draw_diamond(draw, 0, fill, color("outline"))
    if style == "grass":
        for x, y in [(7, 7), (12, 4), (19, 9), (24, 5), (15, 11), (27, 9)]:
            draw.point((x, y), fill=detail)
    elif style == "concrete":
        draw.line((8, 4, 8, 8, 12, 10), fill=detail)
        draw.line((23, 3, 21, 7, 25, 10), fill=detail)
    elif style == "checker":
        draw.line((8, 4, 16, 8, 24, 4), fill=detail)
        draw.line((8, 12, 16, 8, 24, 12), fill=detail)
    elif style == "wood":
        draw.line((7, 7, 16, 3, 25, 7), fill=detail)
        draw.line((7, 10, 16, 14, 25, 10), fill=detail)
    elif style == "water":
        draw.arc((6, 3, 17, 11), 200, 340, fill=detail)
        draw.arc((17, 6, 28, 14), 20, 160, fill=detail)


def make_outside_tile(sprite_id: int, desc: str) -> Image.Image:
    image, draw = new_tile(TILE_WIDTH, TILE_HEIGHT)
    lower = desc.lower()
    if "concrete" in lower or "marble" in lower or "cracked" in lower or "broken" in lower:
        fill, detail, style = color("concrete"), color("concrete_light"), "concrete"
    else:
        fill, detail, style = color("grass"), color("grass_light"), "grass"
    draw_floor(image, draw, fill, detail, style)

    if "corner" in lower or "edge" in lower:
        # A visible path/grass transition. The source description states
        # which material is the base and which material forms the transition.
        overlay = color("grass") if "concrete tile" in lower else color("concrete")
        if "south-west" in lower:
            points = [(0, 8), (16, 8), (16, 15)]
        elif "north-west" in lower:
            points = [(0, 8), (16, 0), (16, 8)]
        elif "north-east" in lower:
            points = [(16, 0), (31, 8), (16, 8)]
        elif "north" in lower:
            points = [(0, 8), (16, 0), (31, 8), (16, 8)]
        elif "west" in lower:
            points = [(0, 8), (16, 0), (16, 15), (0, 8)]
        else:
            points = [(16, 8), (31, 8), (16, 15)]
        draw.polygon(points, fill=overlay)
        draw.line(points + [points[0]], fill=color("concrete_light"))
    if "rocks" in lower:
        draw.ellipse((9, 6, 12, 9), fill=color("stone"))
        draw.ellipse((20, 8, 23, 11), fill=color("concrete_light"))
    if "cracked" in lower or "broken" in lower:
        draw.line((9, 3, 13, 7, 11, 10, 17, 14), fill=color("crack"))
        draw.line((23, 4, 20, 8, 24, 11), fill=color("crack"))
    return image


def make_inside_tile(sprite_id: int, desc: str) -> Image.Image:
    image, draw = new_tile(TILE_WIDTH, TILE_HEIGHT)
    lower = desc.lower()
    if "wooden" in lower:
        fill, detail, style = color("wood"), color("wood_light"), "wood"
    elif "red-blue" in lower:
        fill, detail, style = color("wall"), color("window"), "checker"
    elif "checker" in lower:
        fill, detail, style = color("concrete_dark"), color("concrete_light"), "checker"
    elif "carpet" in lower:
        fill, detail, style = color("window"), color("window_light"), "checker"
    else:
        fill, detail, style = color("concrete"), color("highlight"), "concrete"
    draw_floor(image, draw, fill, detail, style)
    if "light center" in lower:
        draw.polygon([(16, 3), (23, 7), (16, 11), (9, 7)], fill=color("concrete_light"))
    return image


def make_road_tile(sprite_id: int, desc: str) -> Image.Image:
    image, draw = new_tile(TILE_WIDTH, TILE_HEIGHT)
    lower = desc.lower()
    if "concrete" in lower and "road" not in lower:
        draw_floor(image, draw, color("concrete"), color("concrete_light"), "concrete")
        return image

    draw_floor(image, draw, color("asphalt"), color("asphalt_dark"), "concrete")
    if "line" in lower:
        line_color = color("road_white") if "white" in lower else color("road_yellow")
        if "north-south" in lower:
            draw.line((16, 1, 16, 15), fill=line_color, width=1)
        elif "west" in lower or "east" in lower:
            x = 5 if "west" in lower else 26
            draw.line((x, 7, x + (1 if x < 16 else -1), 9), fill=line_color, width=2)
        else:
            draw.line((4, 8, 28, 8), fill=line_color, width=1)
        if "double" in lower:
            draw.line((4, 6, 28, 6), fill=line_color, width=1)
    if "red" in lower:
        draw.line((25, 5, 28, 8, 25, 11), fill=color("flower_red"), width=2)
    return image


def make_pond_tile(desc: str) -> Image.Image:
    image, draw = new_tile(TILE_WIDTH, TILE_HEIGHT)
    draw_floor(image, draw, color("water"), color("water_light"), "water")
    lower = desc.lower()
    if "edge" in lower:
        draw.line((4, 8, 16, 14, 28, 8), fill=color("water_dark"), width=2)
    if "corner" in lower:
        draw.point((16, 8), fill=color("water_dark"))
    if "lilies" in lower:
        draw.ellipse((10, 5, 15, 8), fill=color("hedge_light"))
        draw.ellipse((20, 9, 24, 12), fill=color("hedge"))
    if "plant" in lower:
        draw.line((16, 12, 16, 4), fill=color("hedge_dark"), width=2)
        draw.ellipse((11, 4, 17, 8), fill=color("hedge_light"))
    return image


def make_wall_tile(sprite_id: int, height: int, desc: str, orientation: str) -> Image.Image:
    """Draw a clean, continuous plaster wall segment in an isometric wall cell.

    North and west walls use opposite lighting/bevel directions. Window
    variants get a real opening; doorway variants only draw the short jamb
    fragments described by the map-block inventory.
    """
    image, draw = new_tile(TILE_WIDTH, TILE_HEIGHT * height)
    lower = desc.lower()
    north = orientation == "north_wall"

    # Wall face: restrained plaster rather than the old timber-panel pattern.
    # The one-pixel silhouette margin is retained for transparency/overlap.
    left, right = (2, 29) if north else (1, 28)
    top, bottom = 2, image.height - 2
    face = color("wall") if "outside" in lower else color("concrete")
    shade = color("wall_shadow") if "outside" in lower else color("concrete_dark")
    light = color("wall_light") if "outside" in lower else color("concrete_light")

    draw.rectangle((left, top, right, bottom), fill=face)
    # A narrow side bevel makes the wall volume readable without turning it
    # into a stack of individual wooden boards.
    if north:
        draw.line((left, top, left, bottom), fill=shade, width=2)
        draw.line((right - 1, top, right - 1, bottom), fill=light)
    else:
        draw.line((left, top, left, bottom), fill=light)
        draw.line((right - 1, top, right - 1, bottom), fill=shade, width=2)
    draw.line((left, top, right, top), fill=light, width=2)
    draw.line((left, bottom, right, bottom), fill=shade, width=2)

    # Very subtle horizontal masonry courses; no vertical board seams.
    for y in range(20, bottom - 4, 24):
        draw.line((left + 3, y, right - 3, y), fill=shade)
        if y + 1 < bottom:
            draw.line((left + 3, y + 1, right - 3, y + 1), fill=face)

    if "window" in lower:
        # Windows are set into the wall face. Variants marked left/right are
        # narrow adjoining sections of a wider window opening.
        if "left part" in lower:
            x1, x2 = 7, 17
        elif "right part" in lower:
            x1, x2 = 14, 24
        else:
            x1, x2 = 8, 24
        y1, y2 = 23, min(image.height - 18, 61)
        frame = color("wall_shadow") if "outside" in lower else color("outline")
        draw.rectangle((x1, y1, x2, y2), fill=frame)
        draw.rectangle((x1 + 2, y1 + 2, x2 - 2, y2 - 2), fill=color("window"))
        draw.line((x1 + 2, y1 + 3, x2 - 2, y1 + 3), fill=color("window_light"))
        draw.line(((x1 + x2) // 2, y1 + 2, (x1 + x2) // 2, y2 - 2), fill=color("window_light"))
        draw.line((x1 + 2, (y1 + y2) // 2, x2 - 2, (y1 + y2) // 2), fill=color("window_light"))

    if "doorway" in lower:
        # Doorway sprites are jamb fragments, not complete door leaves.
        # Keep only a narrow masonry pier on the indicated side.
        side = "left" if "left part" in lower else "right"
        jamb_width = 9
        if side == "left":
            x1, x2 = left, left + jamb_width
        else:
            x1, x2 = right - jamb_width, right
        draw.rectangle((x1, top, x2, bottom), fill=face)
        edge_x = x2 if side == "left" else x1
        draw.line((edge_x, top, edge_x, bottom), fill=light if side == "left" else shade, width=2)
        # A small cap indicates the cut edge of the opening.
        draw.line((x1, top + 1, x2, top + 1), fill=light, width=2)

    return image

def make_hedge_tile(height: int, desc: str) -> Image.Image:
    image, draw = new_tile(TILE_WIDTH, TILE_HEIGHT * height)
    base_y = image.height - TILE_HEIGHT
    draw_diamond(draw, base_y, color("grass_dark"), color("outline"))
    lower = desc.lower()
    draw.ellipse((3, base_y - 10, 19, base_y + 7), fill=color("hedge_dark"), outline=color("outline"))
    draw.ellipse((12, base_y - 15, 29, base_y + 5), fill=color("hedge"), outline=color("hedge_dark"))
    draw.ellipse((7, base_y - 19, 23, base_y - 2), fill=color("hedge_light"))
    for x, y in [(8, base_y - 8), (15, base_y - 12), (23, base_y - 7), (18, base_y - 3)]:
        draw.point((x, y), fill=color("leaf"))
    if "holes" in lower:
        draw.ellipse((12, base_y - 8, 17, base_y - 3), fill=TRANSPARENT)
    if "shrub" in lower:
        draw.ellipse((22, base_y - 2, 30, base_y + 5), fill=color("hedge_light"))
    return image


def make_foliage_tile(height: int, desc: str) -> Image.Image:
    image, draw = new_tile(TILE_WIDTH, TILE_HEIGHT * height)
    base_y = image.height - TILE_HEIGHT
    draw_diamond(draw, base_y, color("grass"), color("outline"))
    lower = desc.lower()
    if "flowerbed" in lower or "flower" in lower:
        for x in (8, 15, 22):
            draw.line((x, base_y + 1, x, base_y - 4), fill=color("hedge_dark"))
            draw.ellipse((x - 2, base_y - 8, x + 2, base_y - 4),
                         fill=color("flower_red") if "red" in lower else color("flower_yellow"))
        return image
    trunk_top = max(1, base_y - (height * 9))
    if "tree" in lower:
        draw.rectangle((14, trunk_top + 8, 18, base_y + 3), fill=color("wood_dark"))
        draw.ellipse((3, trunk_top, 29, trunk_top + 24), fill=color("hedge_dark"), outline=color("outline"))
        draw.ellipse((7, trunk_top + 3, 24, trunk_top + 18), fill=color("hedge"))
    else:
        draw.ellipse((3, trunk_top + 7, 29, base_y + 5), fill=color("hedge_dark"), outline=color("outline"))
        draw.ellipse((7, trunk_top + 5, 25, base_y), fill=color("hedge_light"))
    for x, y in [(8, trunk_top + 12), (17, trunk_top + 8), (23, trunk_top + 15)]:
        draw.point((x, y), fill=color("leaf"))
    return image


def make_lamp_tile(height: int, desc: str) -> Image.Image:
    image, draw = new_tile(TILE_WIDTH, TILE_HEIGHT * height)
    base_y = image.height - TILE_HEIGHT
    draw_diamond(draw, base_y, color("concrete"), color("outline"))
    x = 16
    draw.line((x, base_y - 1, x, 3), fill=color("black"), width=2)
    draw.rectangle((11, 1, 21, 7), fill=color("wood_dark"), outline=color("outline"))
    draw.rectangle((13, 2, 19, 6), fill=color("flower_yellow"))
    return image


def make_sprite(sprite_id: int, row: dict[str, str]) -> Image.Image:
    desc = row["source_description"]
    category = row["category"]
    height = int(row["height"]) if row["height"] else 1
    if category in ("north_wall", "west_wall") and not row["height"]:
        height = 3

    if "lamp post" in desc.lower():
        return make_lamp_tile(height, desc)
    if row["type"] == "road" or category == "road":
        return make_road_tile(sprite_id, desc)
    if category == "outside_ground":
        return make_outside_tile(sprite_id, desc)
    if category == "interior_floor":
        return make_inside_tile(sprite_id, desc)
    if category == "pond":
        return make_pond_tile(desc)
    if category in ("north_wall", "west_wall"):
        return make_wall_tile(sprite_id, height, desc, category)
    if category == "hedge":
        return make_hedge_tile(height, desc)
    if category == "foliage":
        return make_foliage_tile(height, desc)
    return make_lamp_tile(height, desc)


def main() -> None:
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    QDATA_DIR.mkdir(parents=True, exist_ok=True)

    with INDEX_CSV.open(newline="", encoding="utf-8") as file:
        rows = {int(row["sprite_id"]): row for row in csv.DictReader(file)}

    if not rows or max(rows) != MAX_SPRITE_ID:
        raise RuntimeError("Unexpected VBlk index CSV: expected maximum sprite ID 210")

    spec_entries = []
    for sprite_id in range(MAX_SPRITE_ID + 1):
        row = rows.get(sprite_id)
        if row is None:
            spec_entries.append(f"    [{sprite_id}] = false,")
            continue
        image = make_sprite(sprite_id, row)
        # CorsixTH map coordinates project one tile to a 64x32 diamond:
        # (x + 1, y) shifts by (32, 16), while (x, y + 1) shifts by
        # (-32, 16). The drawing helpers above use a compact 32x16 canvas;
        # upscale with nearest-neighbour so the generated footprint matches
        # the engine's map geometry without changing the placeholder design.
        image = image.resize(
            (image.width * 2, image.height * 2),
            Image.Resampling.NEAREST,
        )
        filename = f"tile_{sprite_id:03d}.bmp"
        image.save(SOURCE_DIR / filename, format="BMP")
        spec_entries.append(f'    [{sprite_id}] = "{filename}",')

    spec = """local SPEC = {
  sprites = {
""" + "\n".join(spec_entries) + """
  },
  palette = "from bitmap",
  complex = true,
  rnc = false,
  output_tab = "../../Data/VBlk-0.tab",
  output_dat = "../../Data/VBlk-0.dat",
}
return SPEC
"""
    spec_path = SOURCE_DIR / "VBlk-0.spec"
    spec_path.write_text(spec, encoding="utf-8")

    install_palettes()

    lua = os.environ.get("LUA")
    if not lua:
        lua = shutil.which("lua") or shutil.which("lua5.1") or shutil.which("luajit")
    if not lua:
        raise RuntimeError("Lua interpreter not found. Set LUA to its executable path.")
    if not MKSHEET.is_file():
        raise RuntimeError(f"mksheet.lua not found: {MKSHEET}")

    # mksheet.lua defines makeSheet(file) but does not invoke it when run as a
    # script. Load it explicitly and call the function with the generated spec.
    bitmap_dir = MKSHEET.parent
    lua_command = (
        "package.path = " + json.dumps(str(bitmap_dir / "?.lua") + ";") + " .. package.path; "
        "dofile(" + json.dumps(str(MKSHEET)) + "); "
        "makeSheet(" + json.dumps(str(spec_path)) + ")"
    )
    subprocess.run([lua, "-e", lua_command], cwd=SOURCE_DIR, check=True)

    dat = DATA_DIR / "VBlk-0.dat"
    tab = DATA_DIR / "VBlk-0.tab"
    if not dat.is_file() or not tab.is_file():
        raise RuntimeError("mksheet.lua did not produce VBlk-0.dat and VBlk-0.tab")

    print(f"Generated {len(rows)} active VBlk sprites in a {MAX_SPRITE_ID + 1}-entry sheet.")
    print(f"DAT: {dat} ({dat.stat().st_size} bytes)")
    print(f"TAB: {tab} ({tab.stat().st_size} bytes)")
    print(f"Palette: {DATA_DIR / 'MPalette.dat'} and QData/*.pal")


if __name__ == "__main__":
    main()
