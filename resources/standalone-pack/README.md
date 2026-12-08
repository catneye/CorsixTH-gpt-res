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
    legacy_animation_count=5192
    default_campaign=Campaigns/default.campaign

The pack is intentionally incomplete until the static graphics, palettes,
language strings, maps, and campaign are authored. Do not configure this
directory as standalone_resources until the required files are present.
