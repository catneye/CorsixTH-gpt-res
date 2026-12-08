# Standalone resource package: architecture proposal

Status: updated 2026-12-08. The engine now has standalone resource-root and New Game plumbing, plus a CTHG-only animation path. The resource pack is incomplete and has not yet passed a standalone game launch.

## 1. Objective and boundary

The target is a CorsixTH distribution that can start and play without any Theme Hospital installation or original Theme Hospital resource files. All visible Theme Hospital art is to be replaced, including map ground, walls, decorations, objects, machines, people, cursors, and screens. Sound, music, movies, levels, campaigns, and language data must also be considered so that the package is genuinely independent rather than merely visually reskinned.

CorsixTH-owned UI assets and the compiled-in bootstrap font are a separate resource family. They can remain CorsixTH assets, but should be shipped explicitly with the standalone package and must not be confused with original Theme Hospital assets.

## 2. Animation replacement: CTHG-only with preserved numeric IDs

The legacy Graphics:loadAnimations() path loads VSPR-0.DAT/.TAB and four ANI tables, then appends CTHG files. That behavior remains unchanged in legacy mode.

Standalone mode now takes a separate path:
- create a fresh TH.anims() manager;
- set its canvas;
- skip the original VSPR and ANI files;
- load the CTHG files listed by the pack-owned Graphics/file_mapping.txt.

The remaining challenge was that Lua gameplay code contains many numeric animation IDs. The source and runtime evidence establish a legacy animation range of 5192 entries: the first Handyman CTHG animation in the current legacy profile is assigned ID 5192. The standalone pack therefore reserves IDs 0–5191 using a generated CTHG index file containing one transparent placeholder animation per ID. The real named CTHG animations are loaded after this index and receive IDs starting at 5192.

This preserves the existing numeric ID contract without editing hundreds of Lua definitions. As replacement art is completed, placeholder entries can be replaced with actual animation frames at the corresponding IDs. The named groups in later CTHG files remain discoverable through getAnimations(tile_size, name).

The order of files in file_mapping.txt is significant. The engine now iterates that array with ipairs; the legacy index must be first. The standalone loader verifies that the last reserved name resolves to the declared final legacy ID.

This path removes the original VSPR-0 and four ANI files from the standalone animation dependency set. It does not remove the need for a new static VBlk map sheet, other UI sheets, palettes, fonts, or map data.



## 3. Directory package layout and manifest

The first standalone package uses a physical directory root and retains the familiar Data/QData/Levels/Sound directory names where this avoids rewriting verified loaders.

    <resource-root>/
      corsixth-standalone.txt
      Data/
      QData/
      Levels/
      Campaigns/
      Sound/
        Data/
        Midi/
      Anims/       optional
      Intro/       optional
      Graphics/
        file_mapping.txt
        build/
          legacy-animation-index.cthg
          handyman.cthg

CorsixTH-owned Bitmap assets remain in the engine's own Bitmap directory; they are not Theme Hospital dependencies and are not copied into the game-content root.

The text manifest corsixth-standalone.txt requires:

    format_version=1
    charset=cp437
    font_mode=builtin
    strings_mode=lua
    legacy_animation_count=5192
    default_campaign=Campaigns/default.campaign

The default campaign path is relative to the resource root. The engine rejects absolute paths and parent-directory traversal. The selected charset is taken from the manifest rather than from the original Font00V CRC. font_mode=builtin (default) reuses the CorsixTH-embedded CP437 font and requires charset=cp437; font_mode=bitmap loads replacement QData font sheets and supports cp437 or mik. strings_mode=lua (default) loads Lua/standalone_strings.lua in place of Lang-0.dat; strings_mode=legacy retains the binary legacy string-table loader.



## 4. Resource-root contract

The first implementation does not add a layered overlay filesystem. In standalone mode, the existing FileSystem is rooted directly at the standalone resource directory. A missing game-content resource must fail; it must not fall through to a Theme Hospital directory.

The current FileSystem methods continue to serve ordinary Data, QData, Levels, Sound, Anims, and Intro reads/enumeration. The separate paths are:

- CorsixTH-owned Bitmap data remains read by App:readBitmapDataFile() from the engine's Bitmap directory.
- CTHG files are opened from the pack-owned Graphics directory named by the standalone root.
- Campaign and level descriptors use full paths inside the pack; map files are resolved relative to their campaign folder.
- Savegames, screenshots, logs, user campaigns, and user levels remain in user-configured directories, outside the shipped pack.
- font_mode=builtin uses the CorsixTH-embedded CP437 font and needs no external TTF. font_mode=bitmap uses replacement QData font sheets. SoundFonts remain external dependencies unless a redistributable SoundFont is bundled deliberately.

Audio archives and movie discovery already use the rooted FileSystem. Movies still require physical file URIs for the native decoder; the directory package satisfies that requirement without archive extraction.



## 5. Startup and install validation

Legacy mode retains App:checkInstallFolder() and its Theme Hospital validation unchanged.

Standalone mode is selected through the config setting standalone_resources. App:checkStandaloneResourceFolder() then:
1. roots FileSystem at the configured directory;
2. reads corsixth-standalone.txt;
3. validates format_version, charset, legacy_animation_count, and default_campaign;
4. checks the boot-critical Data/QData resources and the CTHG index/mapping files;
5. sets standalone campaign, level, and Graphics directories;
6. returns success without probing Theme Hospital installation files or reading Font00V for CRC detection.

App:init() then follows the normal gameplay initialization path with the full graphics profile. New Game calls loadCampaign() using the manifest's default_campaign instead of loading numeric original level 1 and assigning TH.campaign. The custom campaign and custom level browsers also include the standalone pack's directories.

The validator now includes the known runtime QData sheets, raw screens, GHOST1, and eagerly loaded palettes catalogued in resource-inventory.md. Lang-0.dat is not required in strings_mode=lua; the pack-owned Lua table supplies placeholders until authored strings replace them. QData font sheets are optional when font_mode=builtin; they are required only for font_mode=bitmap. It still cannot validate resources whose runtime role remains unresolved (notably P_COMP.LEX and S_COMP.LEX) or prove that every possible screen path has been exercised.



## 6. Graphics profile requirements

The standalone animation profile is CTHG-only. It uses the 5192-entry placeholder index to preserve the legacy animation ID space, then appends named replacement groups. The build script resources/build-legacy-animation-index.py creates the transparent index file. The Handyman builder also emits its CTHG into the standalone pack.

Static sprite sheets remain in the existing DAT/TAB API. The bundled mksheet.lua encoder supports complex chunks; its simple encoder is still TODO. Standalone Graphics:loadSpriteTable() therefore forces complex=true, while legacy mode preserves the original per-call complex flag. The standalone sheets must all be generated with complex encoding. Raw indexed images use mkraw.lua and their own palettes; bitmap fonts use mkfont.lua.

The replacement art pipeline must cover:
- VBlk-0 map blocks: ground, grass, paths, wall layers, doors, windows, decorations, and UI map tiles;
- QData and Data static sheets: cursors, panels, pull-downs, watch, money, request/fax UI, portraits, and other listed sheets;
- palettes and ghost/shadow data;
- fonts and raw screen images;
- all CTHG animations: patients, staff, machines, furniture, doors, effects, and build previews.

Map tile cells store four layers (ground, north_wall, west_wall, ui). Each layer stores a sprite index in the low byte and draw flags in the high byte. The map editor's built-in presets use active VBlk indices up to 210 (see map-block-art-inventory.md), so the first replacement sheet should preserve indices 0–210. The standalone campaign will use newly authored maps that target this replacement sheet.



## 7. Levels, campaigns, sound, and movies

### Levels and campaigns
- Original campaign maps use `Levels/Level.L1` through `Level.L12`.
- Original difficulty configuration uses `EASY00.SAM` / `FULL00.SAM` / `HARD00.SAM` plus per-level SAM files.
- CorsixTH also has native `.level` and `.campaign` formats and its own overlays/configuration.
- Standalone mode should ship a complete new campaign/level set or explicitly declare that only custom campaigns are supported. It must not retain an unconditional startup dependency on `Level.L1`.

### Sound and music
- Sound effects and speech are stored in numbered `Sound/Data/Sound-<n>.dat` archives and read outside `App:readDataFile`.
- Music is discovered by enumerating `Sound/Midi`; `MIDI.TXT` (or compatible names files) supplies track labels.
- MIDI playback may depend on an external SoundFont. For reproducible standalone behavior, either ship a redistributable SoundFont with appropriate licensing or declare MIDI playback optional and provide another music format.

### Movies
- Movie files are discovered from `Anims` and `Intro` and handed to the native movie decoder using file URIs.
- Movies are optional and depend on the build's FFmpeg support and configuration.
- For the first standalone release, it is reasonable to disable original intro/transition movies and omit them, provided the game flow handles the absence cleanly. New replacement movies can be added later.

## 8. Implementation sequence

1. The 5192-entry CTHG legacy animation index has been generated and committed; regenerate it with the build script if the declared legacy count changes, then verify the final reserved ID is 5191.
2. Build the standalone Handyman CTHG copy and verify that named groups append after the reserved range.
3. Build replacement VBlk and static sheets using complex DAT/TAB encoding, with palettes generated and tested alongside them.
4. Replace QData/Data UI sheets, fonts, raw images, cursors, money/watch graphics, and ghost data.
5. Author a complete standalone campaign and map set; ensure New Game and campaign progression never enter the original TH campaign path.
6. Replace language string data and decide which audio/movie features ship or are deliberately disabled.
7. Complete the lazy-resource inventory and add clean errors for missing pack resources.
8. Launch with standalone_resources configured and the original Theme Hospital directory unavailable. Exercise menu, new game, representative gameplay, save/load, campaign progression, audio, and optional movies.
9. Re-run resource tracing and verify that no original Theme Hospital path is read.
10. Confirm the legacy Theme Hospital profile still works unchanged.


## 9. Acceptance criteria

A build is not considered standalone merely because it launches with a mod or custom graphics mapping enabled. It must meet all of these:
- no Theme Hospital install path is required or probed;
- no original Theme Hospital file is read during startup or representative gameplay;
- all visual elements are supplied by the replacement package or CorsixTH-owned resources;
- the selected campaign and levels load without original `.L1` / `.SAM` files;
- audio behavior is deterministic with the declared optional dependencies;
- missing files produce package-specific errors;
- legacy mode continues to work independently;
- a clean test run succeeds when the original data directory is renamed or inaccessible.

## 10. Open technical questions

- Confirm the 5192 legacy animation count against the exact engine build used for the final pack; the current value is grounded in the existing runtime assignment of the first appended Handyman animation.
- Complete numeric sprite-index inventories for the remaining static QData/Data sheets; the VBlk map-editor index inventory is documented.
- Finish auditing the lazy QData sheets, fonts, raw screens, and ghost data not observed in the demo trace.
- Resolve whether P_COMP.LEX, S_COMP.LEX, and GHOST66.DAT have any runtime role outside the inspected callsites.
- Decide whether speech/SFX archives and MIDI music are replaced, made optional, or disabled for the first standalone release.
- Verify movie-player behavior when Anims/Intro are absent and intro playback is disabled.



### Native animation API follow-up

The inspected committed engine implementation provides these concrete facts:
- `TH.anims()` constructs an empty `animation_manager`.
- `setSheet()` attaches the legacy sheet used by the original animation table loader; CTHG loading creates its own sheet(s).
- `load()` calls `animation_manager::load_from_th_file()`, which explicitly rejects loading if any animation/frame/list/element records already exist. It is the legacy base-table loader, not a general append operation.
- `loadCustom()` calls `animation_manager::load_custom_animations()`. The CTHG reader allocates a private sprite sheet, reads each `SP` sprite block into it, reads `FR` frame blocks, and registers `CA` named animation groups.
- A fresh manager has zero record counts, so the CTHG loader's append offsets begin at zero. No original `.ANI` data is structurally required by this loader.
- The standalone path must set the canvas before loading CTHG, as the CTHG sprite sheet allocates its sprite storage against that render target.

This is source-level validation of the loader design. The standalone implementation now preserves the existing numeric animation ID contract instead of migrating the hundreds of Lua references: a generated CTHG index reserves one placeholder animation for each legacy ID (0–5191), then the named custom CTHG animations are appended. This needs a running-game proof.


### Static sprite-table format constraints

The upstream `sprite_sheet::load_from_th_file()` reader confirms:
- each TAB entry is 6 bytes;
- bytes 0–3 are a little-endian 32-bit offset into the DAT chunk stream;
- byte 4 is sprite width and byte 5 is sprite height (both unsigned 8-bit values);
- the loader allocates one sprite per TAB entry and decodes each sprite from the corresponding DAT offset;
- the `complex` flag is passed from Lua to the native chunk decoder, so replacement generators must match the expected chunk mode for each sheet.

This means the existing native sheet API can load replacement art without Theme Hospital source files, as long as a replacement asset pipeline emits valid TAB/DAT data and compatible palettes. The map sheet is specifically loaded as `Data/VBlk-0` and passed to `Map:setBlocks()`. The map's four layers use the same sheet and encode sprite index in the low byte and draw flags in the high byte.


### CTHG sprite-sheet lifetime constraint

The committed engine snapshot stores CTHG sprite sheets in `std::deque<sprite_sheet> custom_sheets`, while loaded animation elements retain pointers to those sheets. A deque preserves references/pointers to existing elements when additional sheets are appended, so multiple CTHG files can be loaded in sequence without the vector-reallocation hazard described in earlier notes.

The loader constructs each sheet in `custom_sheets` before passing its address to `load_elements()`. This avoids the temporary-stack-object lifetime problem. Keep this stable-address ownership model if the container implementation is changed later.


### Existing repository pipeline compatibility

The legacy custom-graphics mapping still lists only the Handyman CTHG file. The standalone pack has a separate mapping that lists the generated legacy-animation-index.cthg first and handyman.cthg second. The build script writes Handyman output to both the legacy custom-graphics build directory and the standalone pack directory. The native container is std::deque, so multiple CTHG files can safely allocate separate sprite sheets in one manager.

The standalone legacy index is generated by resources/build-legacy-animation-index.py and is committed as a binary build artifact. Handyman's standalone binary is generated by resources/build-handyman-animations.py from the tracked source SVGs. Both use CTHG SP blocks with RGBA sprite data, FR frame blocks, and CA named groups.


### Existing static-art build tools

The engine repository already contains a legacy-compatible static sprite-sheet pipeline under `CorsixTH/Bitmap`:
- `mksheet.lua` combines indexed BMP source sprites into `.tab` / `.dat` files for `Graphics:loadSpriteTable()`;
- `lib_spritesheet.lua` writes the six-byte TAB records and encodes the DAT chunks; the current writer supports complex chunk encoding (the simple encoder is still TODO);
- `mksheet.lua` enforces a maximum sprite width and height of 255 pixels and its supported spec currently requires `complex = true` and `rnc = false`;
- `mkraw.lua` converts one BMP to raw `.dat` plus `.pal`;
- `mkfont.lua` builds bitmap font TAB/DAT/PAL files from a glyph grid;
- menu backgrounds can be supplied directly as PNG files using the `mainmenu_<id>_<width>_<height>.png` naming convention.

The static replacement pipeline therefore does not need a new native sprite-table format. It can reuse CorsixTH's own build tools, provided each source BMP is indexed against the palette selected when the resulting sheet is loaded. `Graphics:loadSpriteTable()` defaults to the cached `MPalette.dat` unless a specific palette is supplied. Palette generation/selection must be an explicit part of the asset build, not an assumption that the BMP's palette is automatically embedded in the TAB/DAT output.

The engine's `Bitmap/readme.txt`, `mksheet.lua`, `lib_spritesheet.lua`, `mkraw.lua`, and `mkfont.lua` are the source references for this pipeline.


### Standalone chunk-mode policy

The bundled mksheet.lua/lib_spritesheet.lua writer supports complex DAT chunks; the simple encoder is still TODO. The standalone profile now forces complex=true in Graphics:loadSpriteTable(), including the VBlk map sheet and legacy callsites that pass false. Legacy Theme Hospital mode keeps its original per-call chunk-mode behavior.

Therefore every standalone DAT/TAB sprite sheet must be generated with complex=true and rnc=false. The mkfont.lua pipeline also emits complex sheets. Raw indexed images use mkraw.lua and are not DAT/TAB sprite sheets.

The earlier per-sheet chunk-mode proposal is no longer needed for the initial standalone profile. It may become relevant only if a future pack deliberately mixes simple and complex encodings.
