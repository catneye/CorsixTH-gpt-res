# Standalone resource pack workspace

This directory is the root of the future self-contained CorsixTH resource pack.

The pack uses the legacy Data/QData directory names for static sprite sheets,
palettes, fonts, language strings, and sound archives, but the main animation
system is CTHG-only.

## Animation build

1. Graphics/build/legacy-animation-index.cthg is already generated and committed.
   Run `python3 resources/build-legacy-animation-index.py` only to regenerate it
   if the declared legacy animation count changes. It reserves IDs 0–5191 using
   transparent placeholders.
2. Run `python3 resources/build-handyman-animations.py` to generate
   Graphics/build/handyman.cthg in this pack as well as the existing legacy
   custom-graphics output.
3. Keep Graphics/file_mapping.txt in this order: the legacy index first,
   then additional animation files.

The standalone manifest must declare:

    format_version=1
    charset=cp437
    font_mode=builtin
    strings_mode=lua
    legacy_animation_count=5192
    default_campaign=Campaigns/default.campaign

With font_mode=builtin, standalone UI text uses CorsixTH's embedded CP437 font; no QData/Font*.DAT/.TAB files are needed. This is the lightweight English/CP437 profile. For a Russian/Mik UI, set charset=mik and font_mode=bitmap, then supply all runtime QData font pairs.

The initial strings_mode=lua table in Lua/standalone_strings.lua supplies safe placeholders for legacy numeric string IDs and removes the Lang-0.dat dependency. Replace those placeholders with authored content as the standalone game is developed.

The pack is intentionally incomplete until the static graphics, palettes,
language strings, maps, and campaign are authored. Do not configure this
directory as standalone_resources until the required files are present.


## First static graphics placeholder

Run (requires Pillow and Lua 5.1; set LUA=lua5.1 if the executable is named differently):

    python3 resources/build-standalone-vblk.py

This generates:
- a 211-entry VBlk-0 DAT/TAB sheet from the source-derived map-editor index;
- simple placeholder grass, paths, floors, roads, walls, doors, windows, hedges, foliage, ponds, and lamp-post art;
- the initial 6-bit MPalette.dat and matching QData palette files.

The generated sheet uses complex encoding, matching standalone Graphics:loadSpriteTable(). The BMP source tiles and VBlk-0.spec are written under source/vblk. This is placeholder art for the first playable build, not final visual design.


## One-command graphics build

The current generated graphics can be built in dependency order with:

    python3 resources/build-standalone-assets.py

This runs the legacy animation index builder, Handyman CTHG builder, VBlk/palette builder, and Data/QData placeholder builder. It requires Pillow, CairoSVG, and Lua 5.1. The output is still a bootstrap set: the map/UI graphics are schematic placeholders and the standalone campaign/map content is authored separately.
