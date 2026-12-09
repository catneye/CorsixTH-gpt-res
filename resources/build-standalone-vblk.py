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
    # A black outline around every 64x32 diamond creates a harsh grid across
    # the whole map. Use a material-matched edge so neighbouring tiles read
    # as one continuous surface.
    edge_by_style = {
        "grass": color("grass_dark"),
        "concrete": color("concrete_dark"),
        "checker": color("concrete_dark"),
        "wood": color("wood_dark"),
        "water": color("water_dark"),
    }
    draw_diamond(draw, 0, fill, edge_by_style.get(style, fill))
    if style == "grass":
        for x, y in [(7, 7), (12, 4), (19, 9), (24, 5), (15, 11), (27, 9)]:
            draw.point((x, y), fill=detail)
    elif style == "concrete":
        draw.line((8, 4, 8, 8, 12, 10), fill=detail)
        draw.line((23, 3, 21, 7, 25, 10), fill=detail)
    elif style == "checker":
        # Keep checker-floor placeholders quiet: a strong X on every tile
        # becomes a distracting high-contrast lattice across the whole room.
        draw.polygon([(16, 5), (20, 8), (16, 11), (12, 8)], fill=detail)
    elif style == "wood":
        draw.line((7, 7, 16, 3, 25, 7), fill=detail)
        draw.line((7, 10, 16, 14, 25, 10), fill=detail)
    elif style == "water":
        draw.arc((6, 3, 17, 11), 200, 340, fill=detail)
        draw.arc((17, 6, 28, 14), 20, 160, fill=detail)


def make_outside_tile(sprite_id: int, desc: str) -> Image.Image:
    image, draw = new_tile(TILE_WIDTH, TILE_HEIGHT)
    lower = desc.lower()
    # Choose the tile's base material from its subject, not from any
    # material mentioned in its transition description. For example,
    # "Grass tile with South-East concrete corner" must start as grass;
    # the concrete is only the overlay mask.
    is_concrete_base = (
        "concrete tile" in lower
        or "marble" in lower
        or "cracked" in lower
        or "broken" in lower
    )
    if is_concrete_base:
        fill, detail, style = color("concrete"), color("concrete_light"), "concrete"
    else:
        fill, detail, style = color("grass"), color("grass_light"), "grass"
    draw_floor(image, draw, fill, detail, style)

    if "corner" in lower or "edge" in lower:
        # The 32x16 diamond has N=(16,0), E=(31,8), S=(16,15),
        # W=(0,8), and centre=(16,8). Build each transition as a
        # correctly oriented half/quarter of that diamond.
        overlay = color("grass") if "concrete tile" in lower else color("concrete")
        if "corner" in lower:
            corners = {
                "north-west": [(0, 8), (16, 0), (16, 8)],
                "north-east": [(16, 0), (31, 8), (16, 8)],
                "south-east": [(16, 8), (31, 8), (16, 15)],
                "south-west": [(0, 8), (16, 8), (16, 15)],
            }
            direction = next((name for name in corners if name in lower), None)
            if direction is None:
                raise ValueError(f"Unknown outside corner direction: {desc}")
            points = corners[direction]
        else:
            edges = {
                "north": [(0, 8), (16, 0), (31, 8), (16, 8)],
                "east": [(16, 0), (31, 8), (16, 15), (16, 8)],
                "south": [(0, 8), (16, 8), (31, 8), (16, 15)],
                "west": [(0, 8), (16, 0), (16, 15), (16, 8)],
            }
            direction = next((name for name in edges if name in lower), None)
            if direction is None:
                raise ValueError(f"Unknown outside edge direction: {desc}")
            points = edges[direction]
        # The transition is an in-tile material mask, not a raised seam.
        # Do not outline its internal boundary: the tile's outer diamond
        # already has a material-matched edge from draw_floor().
        draw.polygon(points, fill=overlay)

        # The base diamond was outlined before the transition mask was
        # applied. Repaint each outer edge using the material actually
        # present at its midpoint; otherwise a grass-coloured outline can
        # remain on a concrete corner (and vice versa), creating small
        # triangular-looking leaks at road junctions.
        edge_samples = [
            ((16, 0), (31, 8), (23, 4)),
            ((31, 8), (16, 15), (23, 11)),
            ((16, 15), (0, 8), (8, 11)),
            ((0, 8), (16, 0), (8, 4)),
        ]
        for start, end, sample in edge_samples:
            material = image.getpixel(sample)
            if material == overlay:
                edge = color("grass_dark") if overlay == color("grass") else color("concrete_dark")
            else:
                edge = color("grass_dark") if fill == color("grass") else color("concrete_dark")
            draw.line((start, end), fill=edge, width=1)
    if "rocks" in lower:
        draw.ellipse((9, 6, 12, 9), fill=color("stone"))
        draw.ellipse((20, 8, 23, 11), fill=color("concrete_light"))
    if "cracked" in lower or "broken" in lower:
        draw.line((9, 3, 13, 7, 11, 10, 17, 14), fill=color("crack"))
        draw.line((23, 4, 20, 8, 24, 11), fill=color("crack"))
    return image



def validate_outside_transition_tiles() -> None:
    # Catch swapped base/overlay materials before producing the VBlk sheet.
    grass_corner = make_outside_tile(
        6, "Grass tile with South-East concrete corner"
    )
    if grass_corner.getpixel((20, 11)) != color("concrete"):
        raise RuntimeError("Grass/concrete transition lost its concrete corner")
    # The base is textured, so its pixels may be grass_light/grass_dark;
    # only assert that the base sample was not overwritten by the overlay.
    if grass_corner.getpixel((12, 11)) == color("concrete"):
        raise RuntimeError("Grass/concrete transition has the wrong base material")

    concrete_corner = make_outside_tile(
        14, "Concrete tile with North-East grass corner"
    )
    if concrete_corner.getpixel((20, 4)) != color("grass"):
        raise RuntimeError("Concrete/grass transition lost its grass corner")
    if concrete_corner.getpixel((12, 11)) == color("grass"):
        raise RuntimeError("Concrete/grass transition has the wrong base material")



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
    """Draw a projected isometric wall face on the full 64px sprite canvas."""
    image, draw = new_tile(TILE_WIDTH, TILE_HEIGHT * height)
    lower = desc.lower()
    north = orientation == "north_wall"

    # A floor diamond is 64x32 after the 2x build scale. Its north edge
    # runs from (32,0) to (64,16); its west edge runs from (0,16) to (32,0).
    # Wall faces are vertical extrusions of those sloped edges. In this
    # generator's 32x16 coordinate system the wall therefore occupies a
    # parallelogram, not a rectangular half-canvas.
    # draw_layer() places a height-H sprite at tile_y - H + 32.
    # The floor diamond's north/west edge is at tile_y, not tile_y + 16.
    # Therefore the wall base must be H - 32 output pixels from the sprite
    # origin. In this compact 2x source image that is a 16px offset.
    wall_bottom = TILE_HEIGHT * height - 16
    if north:
        polygon = [(16, 0), (32, 8), (32, wall_bottom),
                   (16, wall_bottom - 8)]
        window_x = (21, 28)
    else:
        polygon = [(0, 8), (16, 0), (16, wall_bottom - 8),
                   (0, wall_bottom)]
        window_x = (4, 11)

    outside = "outside" in lower
    face = color("wall") if outside else color("concrete")
    shade = color("wall_shadow") if outside else color("concrete_dark")
    light = color("wall_light") if outside else color("concrete_light")

    draw.polygon(polygon, fill=face)
    # Highlight the upper edge and shade the lower edge. The vertical wall
    # body remains continuous between neighbouring projected map tiles.
    draw.line(polygon[:2], fill=light, width=1)
    draw.line(polygon[2:], fill=shade, width=1)
    if north:
        draw.line((32, 8, 32, wall_bottom), fill=shade)
    else:
        draw.line((0, 8, 0, wall_bottom), fill=shade)

    # A few restrained horizontal courses give scale without board-like
    # vertical seams. Clip each line to the sloping wall silhouette.
    for y in range(12, TILE_HEIGHT * height - 8, 14):
        # Clip each course to the actual parallelogram scanline. The lower
        # edge begins to slope only in the final 8 compact pixels.
        lower_edge_offset = max(0, y - (TILE_HEIGHT * height - 16)) * 2
        if north:
            x1 = 16 + lower_edge_offset
            x2 = 32
        else:
            x1 = 0
            x2 = 16 - lower_edge_offset
        if x1 + 1 < x2 - 1:
            draw.line((x1 + 1, y, x2 - 1, y), fill=shade)

    if "window" in lower:
        x1, x2 = window_x
        # Keep the window above the sloping floor-edge base. On a
        # three-tile wall the lower silhouette is already at y=24..32;
        # the previous y=34 window bottom leaked into the transparent area.
        y1, y2 = 12, min(wall_bottom - 10, 22)
        draw.rectangle((x1, y1, x2, y2), fill=shade)
        draw.rectangle((x1 + 1, y1 + 1, x2 - 1, y2 - 1), fill=color("window"))
        draw.line((x1 + 1, y1 + 2, x2 - 1, y1 + 2), fill=color("window_light"))
        draw.line(((x1 + x2) // 2, y1 + 1, (x1 + x2) // 2, y2 - 1),
                  fill=color("window_light"))
    # Doorway left/right labels identify which side of the entrance this
    # full wall tile occupies; they do not mean half of the sprite is empty.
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

    validate_outside_transition_tiles()

    spec_entries = []
    for sprite_id in range(MAX_SPRITE_ID + 1):
        row = rows.get(sprite_id)
        if row is None:
            spec_entries.append(f"    [{sprite_id}] = false,")
            continue
        image = make_sprite(sprite_id, row)
        # CorsixTH map coordinates project one tile to a 64x32 diamond:
        # (x + 1, y) shifts by (32, 16), while (x, y + 1) shifts by
        # (-32, 16). Floor helpers draw a compact 32x16 diamond; wall helpers
        # draw the corresponding 32px-wide sloped face at its full height.
        # Upscale both with nearest-neighbour to match engine pixel geometry.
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
