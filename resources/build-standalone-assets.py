#!/usr/bin/env python3
"""Build and preflight all currently implemented standalone resources.

Run from the repository root:

    python3 resources/build-standalone-assets.py

The result is a first-playable placeholder asset set, not final artwork.
Requires Pillow, CairoSVG, and Lua 5.1. Set LUA=lua5.1 if needed.
"""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path

from PIL import Image
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "resources" / "standalone-pack"
BUILDERS = [
    "build-legacy-animation-index.py",
    "build-handyman-animations.py",
    "build-standalone-vblk.py",
    "build-standalone-static-placeholders.py",
]
DATA_SHEETS = ["MPointer", "Panel02V", "PullDV", "Watch01V", "Money01V"]
QDATA_SHEETS = [
    "SPointer", "Award03V", "Bank02V", "DrugN02V", "Fax02V",
    "Graph02V", "Lettr02V", "Pol02V", "Rep02V", "Res02V",
    "Staff02V", "Town02V", "Req00V", "Req01V", "Req02V",
    "Req03V", "Req04V", "Req05V", "Req06V", "Req09V",
    "Req10V", "Req11V", "Req12V", "Req13V",
]
RAW_IMAGES = [
    "Face01V", "Fax01V", "Load01V", "Award01V", "Award02V",
    "Bank01V", "DrugN01V", "Graph01V", "Pol01V", "Rep01V",
    "Res01V", "Staff01V", "Stat01V", "Town01V",
]
PALETTES = [
    "Area01V", "Award01V", "Award02V", "Bid01V", "Brief01V",
    "Cred01V", "Fame01V", "Fax01V", "Load01V", "Main01M",
    "Pref01V", "Score01V", "Bank01V", "DrugN01V", "Graph01V",
    "Pol01V", "Rep01V", "Res01V", "Staff01V", "Stat01V",
    "Title01V", "Town01V",
]


def require_file(relative: str, minimum_size: int = 1) -> Path:
    path = PACK / relative
    if not path.is_file():
        raise RuntimeError(f"Missing standalone resource: {relative}")
    if path.stat().st_size < minimum_size:
        raise RuntimeError(f"Standalone resource is too small: {relative}")
    return path


def check_tab(path: Path, minimum_sprites: int) -> None:
    size = path.stat().st_size
    if size % 6:
        raise RuntimeError(f"Invalid TAB length (not a multiple of 6): {path}")
    if size // 6 < minimum_sprites:
        raise RuntimeError(
            f"TAB has {size // 6} sprites, expected at least {minimum_sprites}: {path}"
        )


def check_vblk_wall_art() -> None:
    """Catch blank wall faces and wall sprites that occupy both projected halves."""
    source_dir = PACK / "source" / "vblk"
    with (ROOT / "docs" / "map-block-sprite-index.csv").open(
        newline="", encoding="utf-8"
    ) as file:
        rows = {int(row["sprite_id"]): row for row in csv.DictReader(file)}

    for sprite_id, row in rows.items():
        category = row["category"]
        description = row["source_description"].lower()
        if category not in ("north_wall", "west_wall") or "lamp post" in description:
            continue
        path = source_dir / f"tile_{sprite_id:03d}.bmp"
        if not path.is_file():
            raise RuntimeError(f"Missing generated wall source image: {path}")
        with Image.open(path) as source:
            image = source.convert("P")
            # Each map tile advances 32px along the wall. North uses the
            # right half of the 64px canvas; west uses the left half.
            visible_x = range(32, 64) if category == "north_wall" else range(0, 32)
            # The source artwork is 32px wide and is enlarged 2x with
            # nearest-neighbour. Source x=16 therefore occupies destination
            # columns 32 and 33; both belong to the wall's shared boundary.
            # The genuinely empty west-wall half starts at destination x=34.
            transparent_x = range(0, 32) if category == "north_wall" else range(34, 64)
            sample_y = image.height // 2
            if all(image.getpixel((x, sample_y)) == 255 for x in visible_x):
                raise RuntimeError(f"Wall sprite {sprite_id} has no visible wall face")
            if any(image.getpixel((x, sample_y)) != 255 for x in transparent_x):
                raise RuntimeError(
                    f"Wall sprite {sprite_id} fills both halves of the projected tile"
                )

            # The upper edge must slope with the isometric projection:
            # north runs down-right, west runs down-left.
            if category == "north_wall":
                inside_point, outside_point = (40, 8), (56, 8)
            else:
                inside_point, outside_point = (24, 8), (8, 8)
            if image.getpixel(inside_point) == 255:
                raise RuntimeError(f"Wall sprite {sprite_id} is missing its sloped upper face")
            if image.getpixel(outside_point) != 255:
                raise RuntimeError(f"Wall sprite {sprite_id} has a rectangular, not sloped, upper edge")

            # draw_layer() aligns the sprite bottom at tile_y + 32. The wall
            # base must therefore occupy output y=64..80, matching the
            # floor diamond's north/west edge; the final 16px stay transparent.
            if category == "north_wall":
                base_points = ((40, 68), (56, 76))
                below_base_points = ((40, 84), (56, 84))
            else:
                base_points = ((24, 68), (8, 76))
                below_base_points = ((24, 84), (8, 84))
            if any(image.getpixel(point) == 255 for point in base_points):
                raise RuntimeError(f"Wall sprite {sprite_id} does not reach its floor-edge base")
            if any(image.getpixel(point) != 255 for point in below_base_points):
                raise RuntimeError(f"Wall sprite {sprite_id} extends below its floor-edge base")

            # The vertical side border must stop at the same base line too.
            side_border_below = (63, 84) if category == "north_wall" else (0, 84)
            if image.getpixel(side_border_below) != 255:
                raise RuntimeError(
                    f"Wall sprite {sprite_id} side border leaks below its floor-edge base"
                )


def check_vblk_dimensions(path: Path) -> None:
    tab = path.read_bytes()
    index_csv = ROOT / "docs" / "map-block-sprite-index.csv"
    with index_csv.open(newline="", encoding="utf-8") as file:
        rows = csv.DictReader(file)
        for row in rows:
            sprite_id = int(row["sprite_id"])
            category = row["category"]
            # Pond plants (IDs 72-73) are overlays contained within the
            # water tile diamond; their CSV height describes the map-editor
            # object class, not an extra vertical sprite footprint.
            if category == "pond":
                expected_height = 1
            else:
                expected_height = int(row["height"]) if row["height"] else (
                    3 if category in ("north_wall", "west_wall") else 1
                )
            record = tab[sprite_id * 6:(sprite_id + 1) * 6]
            if len(record) != 6:
                raise RuntimeError(f"VBlk TAB is missing sprite {sprite_id}")
            width, height = record[4], record[5]
            expected = (64, expected_height * 32)
            if (width, height) != expected:
                raise RuntimeError(
                    f"VBlk sprite {sprite_id} has dimensions {width}x{height}; "
                    f"expected {expected[0]}x{expected[1]} for CorsixTH map geometry"
                )


def check_lua(lua: str) -> None:
    strings = PACK / "Lua" / "standalone_strings.lua"
    mapping = PACK / "Graphics" / "file_mapping.txt"
    campaign = PACK / "Campaigns" / "default.campaign"
    command = (
        "local s=dofile(" + json.dumps(str(strings)) + "); "
        "assert(type(s)=='table' and #s==64, 'string table must have 64 sections; got '..tostring(#s)); "
        "local m={{}}; local mi=2; local ms=1; while true do local v=s[23][mi]; "
        "assert(v~=nil, 'section 23 is missing the menu terminator ..'); "
        "if v=='.' then ms=ms+1; m[ms]={} elseif v=='..' then break "
        "else m[ms][#m[ms]+1]=v end; mi=mi+1; "
        "assert(mi<512, 'section 23 menu parser did not terminate'); end; "
        "assert(#m[1]>=5 and #m[2]>=2 and #m[3]>=9 and #m[4]>=3 and "
        "#m[5]>=9 and #m[6]>=26 and #m[7]>=8 and #m[9]>=10 and #m[12]>=5, "
        "'section 23 menu groups are incomplete'); "

        "assert(#s[39]==25, 'section 39 length mismatch: '..tostring(#s[39])); "
        "assert(#s[54]==26, 'section 54 length mismatch: '..tostring(#s[54])); "
        "assert(#s[57]==64, 'section 57 length mismatch: '..tostring(#s[57])); "
        "assert(#s[46]==38, 'section 46 length mismatch: '..tostring(#s[46])); "
        "assert(#s[47]==16, 'section 47 length mismatch: '..tostring(#s[47])); "
        "local n54=0; for i=2,#s[54] do if s[54][i]=='..' then break end; "
        "if s[54][i]=='.' then n54=n54+1 end; end; "
        "assert(n54==12 and s[54][#s[54]]=='..', 'section 54 must contain 12 terminated level sections'); "
        "local n57=0; for i=14,#s[57] do if s[57][i]=='..' then break end; "
        "if s[57][i]=='.' then n57=n57+1 end; end; "
        "assert(n57==25 and s[57][#s[57]]=='..', 'section 57 must contain 25 terminated room sections'); "
        "assert(#s[48]==16, 'section 48 length mismatch: '..tostring(#s[48])); "
        "dofile(" + json.dumps(str(mapping)) + "); "
        "assert(type(file_mapping)=='table', 'file_mapping is not a table'); "
        "assert(file_mapping[1]=='build/legacy-animation-index.cthg', 'legacy CTHG mapping mismatch'); "
        "assert(file_mapping[2]=='build/handyman.cthg', 'handyman CTHG mapping mismatch'); "
        "assert(loadfile(" + json.dumps(str(campaign)) + "), 'default campaign is not valid Lua'); "
        "local sep=package.config:sub(1,1); "
        "local campaign_dir=" + json.dumps(str(campaign.parent)) + "; "
        "dofile(" + json.dumps(str(campaign)) + "); "
        "assert(type(levels)=='table' and #levels>0, 'default campaign has no levels'); "
        "for _, name in ipairs(levels) do "
        "assert(type(name)=='string' and name~='' and not name:find('..',1,true), 'invalid campaign level path'); "
        "local p=campaign_dir..sep..name; "
        "local f=assert(io.open(p,'rb'), 'campaign level missing: '..p); "
        "local d=f:read('*a'); f:close(); "
        "local m=assert(d:match([=[%%MapFile%s*=%s*[\"']([^\"']+)[\"']]=]), 'level has no MapFile: '..name); "
        "assert(m:sub(1,1)~=sep and not m:find('..',1,true), 'invalid map path: '..m); "
        "local mp=campaign_dir..sep..m; "
        "local mf=assert(io.open(mp,'rb'), 'campaign map missing: '..mp); mf:close(); "
        "end; "
    )
    subprocess.run([lua, "-e", command], cwd=ROOT, check=True)


def preflight() -> None:
    required = [
        "corsixth-standalone.txt",
        "Graphics/file_mapping.txt",
        "Graphics/build/legacy-animation-index.cthg",
        "Graphics/build/handyman.cthg",
        "Lua/standalone_strings.lua",
        "Campaigns/default.campaign",
        "Campaigns/example.level",
        "Campaigns/Example.map",
        "Data/MPalette.dat",
        "Data/VBlk-0.dat",
        "Data/VBlk-0.tab",
        "QData/Ghost1.dat",
    ]
    for relative in required:
        require_file(relative)

    require_file("Data/MPalette.dat", 768)
    require_file("QData/Ghost1.dat", 7 * 256)
    check_tab(PACK / "Data" / "VBlk-0.tab", 211)
    check_vblk_dimensions(PACK / "Data" / "VBlk-0.tab")
    check_vblk_wall_art()

    for name in DATA_SHEETS:
        require_file(f"Data/{name}.dat")
        check_tab(require_file(f"Data/{name}.tab"), 512)
    for name in QDATA_SHEETS:
        require_file(f"QData/{name}.dat")
        check_tab(require_file(f"QData/{name}.tab"), 512)
    for name in RAW_IMAGES:
        expected = 65 * 1350 if name == "Face01V" else 640 * 480
        require_file(f"QData/{name}.dat", expected)
    for name in PALETTES:
        require_file(f"QData/{name}.pal", 768)

    lua = os.environ.get("LUA")
    if not lua:
        lua = shutil.which("lua") or shutil.which("lua5.1") or shutil.which("luajit")
    if not lua:
        raise RuntimeError("Lua interpreter not found for standalone pack preflight")
    check_lua(lua)


def main() -> None:
    for name in BUILDERS:
        script = ROOT / "resources" / name
        if not script.is_file():
            raise RuntimeError(f"Missing resource builder: {script}")
        print(f"\n=== {name} ===", flush=True)
        subprocess.run([sys.executable, str(script)], cwd=ROOT, check=True)

    print("\n=== Standalone pack preflight ===", flush=True)
    preflight()
    print("\nStandalone graphics resources generated and preflighted successfully.")


if __name__ == "__main__":
    main()
