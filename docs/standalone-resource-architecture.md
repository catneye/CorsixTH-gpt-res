# Standalone resource package: architecture proposal

Status: design derived from the static source audit. This is not an engine implementation and does not claim that a standalone build is already possible.

## 1. Objective and boundary

The target is a CorsixTH distribution that can start and play without any Theme Hospital installation or original Theme Hospital resource files. All visible Theme Hospital art is to be replaced, including map ground, walls, decorations, objects, machines, people, cursors, and screens. Sound, music, movies, levels, campaigns, and language data must also be considered so that the package is genuinely independent rather than merely visually reskinned.

CorsixTH-owned UI assets and the compiled-in bootstrap font are a separate resource family. They can remain CorsixTH assets, but should be shipped explicitly with the standalone package and must not be confused with original Theme Hospital assets.

## 2. Why the current custom graphics mapping is not enough

The current `Graphics:loadAnimations()` flow first loads the original sprite sheet (`VSPR-0.DAT`) and the four original animation tables (`VSTART-1.ANI`, `VFRA-1.ANI`, `VLIST-1.ANI`, `VELE-1.ANI`). It then calls `loadCustom()` for CTHG files listed by `file_mapping.txt`.

The CTHG loader has an important capability: each CTHG file contains its own sprite count, sprite pixel data, animation frames, and named animation groups. The native `animation_manager::load_custom_animations()` constructs a new `sprite_sheet` for the CTHG sprites and appends the associated records. Its data structures begin with zero counts in a newly created `TH.anims()`, so the loader does not inherently require the original animation tables to have been loaded first. The Lua binding exposes `setCanvas()` and `loadCustom()`, allowing a standalone path to create an animation manager, set its canvas, and load only CTHG files.

This means the animation subsystem may be made independent of `VSPR-0.DAT` and the four original `.ANI` tables without inventing a new native animation format. The existing `Graphics:loadAnimations()` function still unconditionally loads the original files, so a separate standalone branch is required. More importantly, all gameplay references to original numeric animation IDs must be migrated to IDs/groups provided by the replacement CTHG set. Named CTHG groups can be retrieved through the existing `getAnimations(tile_size, name)` binding. The CTHG route is therefore technically promising, but it does not automatically remap the many original numeric IDs used throughout Lua.

The static map has a separate requirement. The native map renderer draws floor, north-wall, west-wall, and UI tile layers from one configured sprite sheet. The ordinary `TH.sheet():load()` interface reads the legacy TAB/DAT sprite-table/chunk format. The upstream native reader documents the TAB record as exactly six bytes: a 32-bit little-endian offset into DAT, followed by one-byte width and one-byte height. It decodes each sprite's chunk stream from that offset. This makes a replacement sheet generator feasible without using any original image data, but the generator must emit the expected chunk encoding and the selected `complex` mode must match the DAT stream.

Map tile cells store four layers (`ground`, `north_wall`, `west_wall`, `ui`). For each layer, the lower byte is the sprite index and the upper byte contains draw flags. The native map renderer uses the sheet supplied through `Map:setBlocks()`. Therefore, a new map-art set can retain the existing binary table/chunk interface while replacing all pixel data, but it must either preserve the numeric tile IDs expected by map files or migrate every map's tile IDs together with the sheet.

## 3. Recommended first implementation: directory-based resource package

Start with a directory package, not a compressed archive. This is the lowest-risk format because existing game code and the movie decoder already understand filesystem paths and file URIs.

Proposed layout (names are provisional):

```text
CorsixTH-standalone/
  resource-pack/
    manifest.lua
    Data/
    QData/
    Levels/
    Sound/
      Data/
      Midi/
    Anims/
    Intro/
    Bitmap/
    Graphics/
      Animations/
      Fonts/
  UserData/
```

The manifest should declare at least:
- package schema version and package identifier;
- minimum/maximum supported CorsixTH resource API version;
- graphics profile identifier and required replacement atlas/table files;
- language/charset policy;
- available levels and campaigns;
- sound/music/movie feature flags and their resource locations;
- optional resources and fallback policy.

Do not copy the original Theme Hospital directory structure blindly. Keep compatibility path names only where they simplify a verified loader path. Package metadata should be the source of truth for what is required.

## 4. Resource provider contract

Add a resource-provider abstraction with a stable virtual path namespace. The first implementation can use directory roots only.

Required operations:
- `readContents(path)`;
- `listFiles(path)`;
- `fileExists(path)`;
- `fileSize(path)`;
- `fileUri(path)` for resources consumed by external decoders.

The provider should resolve paths in a deterministic order, for example:
1. active standalone package;
2. CorsixTH-owned built-in/resource directory;
3. optional legacy Theme Hospital provider, only when legacy mode is explicitly selected.

For the standalone mode, the third layer must be disabled: a missing package resource must fail clearly rather than silently falling back to an original Theme Hospital file. This prevents accidental mixed-art installations.

The existing `FileSystem` abstraction is the natural integration point for ordinary reads and directory enumeration. However, the current code has bypasses that must be migrated or explicitly handled:
- `App:readBitmapDataFile()` opens files directly with `io.open`;
- `App:readMapDataFile()` accepts absolute paths and otherwise reads from `Levels`;
- `Graphics:loadAnimations()` opens CTHG files directly;
- custom TTF font loading checks configured/compiled/local filesystem paths;
- `Audio` reads sound archive data directly and uses filesystem enumeration for MIDI;
- `MoviePlayer` enumerates movie folders and passes file URIs to the native decoder.

A virtual archive provider cannot safely implement `fileUri` by returning a made-up path. If compressed/archive packages are desired later, movies need either temporary extraction/materialization or a native decoder API that reads through the provider.

## 5. Startup and install validation

Current startup validation is explicitly Theme Hospital-specific:
- `App:checkInstallFolder()` constructs a FileSystem rooted at `theme_hospital_install`;
- it requires `Data/VBlk-0.tab`, `Levels/Level.L1`, and `QData/SPointer.dat`;
- it reads `QData/Font00V.dat` and uses its CRC to choose the charset;
- it probes `DataM/Demo.dat` to distinguish demo from full data;
- it performs legacy file-size checks, including `BUTTON01.DAT` for demo.

Standalone mode must not call this validation as its source of truth. It should:
1. locate and parse the standalone manifest;
2. validate the package schema and required files declared by the selected profile;
3. obtain charset/language behavior from manifest metadata or a defined package default;
4. select a standalone graphics profile rather than inferring `base`, `demo`, or `full` from the presence of original files;
5. report missing package resources by virtual path.

Legacy mode should retain the existing checks unchanged until standalone mode is stable.

## 6. Graphics profile requirements

The standalone graphics profile must define the full relationship between:
- replacement sprite sheet(s);
- sprite table/index data;
- animation tables and frame records;
- animation IDs referenced by Lua gameplay definitions;
- map block sheet and floor/wall/decorator tile IDs;
- palettes and transparency conventions;
- cursors and UI screen assets;
- font assets and charset mappings.

CTHG can remain a supported extension format, but the standalone path must not depend on loading original animation tables first. One possible staged route is to define a complete replacement base atlas/table set and use CTHG only for additional animations; another is to add a new native-readable package format. The CTHG-only animation route is now supported by the inspected native API and should be prototyped before considering a new animation format. The remaining decision concerns the static sprite/map sheets, not the animation format.

Numeric IDs embedded in Lua are a migration risk: a file-complete resource package can still render the wrong sprite if the replacement tables do not preserve or deliberately remap those IDs. Build a separate ID cross-reference as graphics replacement proceeds.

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

## 8. Proposed implementation sequence

1. **Runtime evidence:** run the instrumentation in `resource-runtime-trace.md` against the exact local engine revision and a full data set. Exercise all screens and gameplay features available.
2. **Resource classification:** turn the trace into a path manifest separating original game data, CorsixTH-owned assets, user data, and optional external files.
3. **Provider API:** add the directory-based layered provider and route ordinary FileSystem access through it. Keep legacy behavior as the default until tests pass.
4. **Bypass migration:** migrate bitmap, map, CTHG, audio, and movie access paths to the provider contract or document why a particular path remains external.
5. **Standalone startup mode:** add manifest-based validation and a standalone graphics profile without weakening legacy startup validation.
6. **Graphics replacement:** replace the base world atlas/tables and map sheet, then migrate gameplay animation IDs and all remaining art families.
7. **Non-visual independence:** add levels/campaigns, sound, music, optional movies, and language resources.
8. **No-original-data test:** launch and complete representative gameplay with the original Theme Hospital path unavailable. Verify no file reads fall through to it.
9. **Packaging/licensing:** audit all shipped assets, fonts, soundfonts, and media for redistribution rights before release.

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

These require source-level or runtime verification before implementation decisions are finalized:
- exact native animation API support for constructing a complete animation set without legacy `.ANI` tables;
- exact map sheet/table ID expectations and the minimal set of native tile layers;
- whether any local engine changes add resource readers absent from upstream;
- runtime use, if any, of `P_COMP.LEX`, `S_COMP.LEX`, and `GHOST66.DAT`;
- movie decoder behavior when files come from a package provider rather than a physical file.


### Native animation API follow-up

The inspected upstream implementation provides these concrete facts:
- `TH.anims()` constructs an empty `animation_manager`.
- `setSheet()` attaches the legacy sheet used by the original animation table loader; CTHG loading creates its own sheet(s).
- `load()` calls `animation_manager::load_from_th_file()`, which explicitly rejects loading if any animation/frame/list/element records already exist. It is the legacy base-table loader, not a general append operation.
- `loadCustom()` calls `animation_manager::load_custom_animations()`. The CTHG reader allocates a private sprite sheet, reads each `SP` sprite block into it, reads `FR` frame blocks, and registers `CA` named animation groups.
- A fresh manager has zero record counts, so the CTHG loader's append offsets begin at zero. No original `.ANI` data is structurally required by this loader.
- The standalone path must set the canvas before loading CTHG, as the CTHG sprite sheet allocates its sprite storage against that render target.

This is source-level validation of the loader design, not yet a running-game proof. It must still be tested with a minimal CTHG-only manager, then with the game's Lua animation tables converted away from original numeric IDs.


### Static sprite-table format constraints

The upstream `sprite_sheet::load_from_th_file()` reader confirms:
- each TAB entry is 6 bytes;
- bytes 0–3 are a little-endian 32-bit offset into the DAT chunk stream;
- byte 4 is sprite width and byte 5 is sprite height (both unsigned 8-bit values);
- the loader allocates one sprite per TAB entry and decodes each sprite from the corresponding DAT offset;
- the `complex` flag is passed from Lua to the native chunk decoder, so replacement generators must match the expected chunk mode for each sheet.

This means the existing native sheet API can load replacement art without Theme Hospital source files, as long as a replacement asset pipeline emits valid TAB/DAT data and compatible palettes. The map sheet is specifically loaded as `Data/VBlk-0` and passed to `Map:setBlocks()`. The map's four layers use the same sheet and encode sprite index in the low byte and draw flags in the high byte.


### CTHG sprite-sheet lifetime constraint

The native `animation_manager` stores CTHG sprite sheets in `std::vector<sprite_sheet> custom_sheets`, while loaded animation elements retain pointers to those sheets. Consequently, the address of each stored sheet must remain stable for as long as animation elements refer to it.

The user's local engine change to construct the sheet in `custom_sheets` before passing its address to `load_elements()` addresses the temporary-stack-object lifetime problem in the upstream implementation. There is a second consideration for a standalone pack that loads several CTHG files: later vector growth can reallocate the vector and invalidate pointers to earlier sheets. The implementation must therefore either reserve sufficient capacity before loading all CTHG files, use a container/ownership scheme with stable object addresses, or deliberately bundle all replacement animations into one CTHG file. The current resource repository's `file_mapping.txt` lists one CTHG file, so the single-file approach is already compatible with the present layout; it should be retained or the native storage changed before splitting the animation set across multiple CTHG files.


### Existing repository pipeline compatibility

The current resource branch already follows the safer single-file arrangement for Handyman animations:
- `resources/build-handyman-animations.py` generates one combined `resources/custom-graphics/build/handyman.cthg`;
- `resources/custom-graphics/file_mapping.txt` currently lists only that one CTHG file;
- the builder writes CTHG `SP` blocks with RGBA sprite data, `FR` frame blocks, and `CA` named groups.

Thus the current Handyman CTHG pipeline is a useful prototype for the standalone animation profile and avoids multiple custom-sheet allocations in one animation-manager load. The generated CTHG file is a build artifact and is not present in the GitHub tree; the script and its source SVGs are the tracked inputs. The build script's configured frame/animation set should be treated as the current source of truth, not older runtime log counts.


### Existing static-art build tools

The engine repository already contains a legacy-compatible static sprite-sheet pipeline under `CorsixTH/Bitmap`:
- `mksheet.lua` combines indexed BMP source sprites into `.tab` / `.dat` files for `Graphics:loadSpriteTable()`;
- `lib_spritesheet.lua` writes the six-byte TAB records and encodes the DAT chunks; the current writer supports complex chunk encoding (the simple encoder is still TODO);
- `mksheet.lua` enforces a maximum sprite width and height of 255 pixels and its supported spec currently requires `complex = true` and `rnc = false`;
- `mkraw.lua` converts one BMP to raw `.dat` plus `.pal`;
- `mkfont.lua` builds bitmap font TAB/DAT/PAL files from a glyph grid;
- menu backgrounds can be supplied directly as PNG files using the `mainmenu_<id>_<width>_<height>.png` naming convention.

The static replacement pipeline therefore does not need a new native sprite-table format. It can reuse CorsixTH's own build tools, provided each source BMP is indexed against the palette selected when the resulting sheet is loaded. `Graphics:loadSpriteTable()` defaults to the cached `MPalette.dat` unless a specific palette is supplied. Palette generation/selection must be an explicit part of the asset build, not an assumption that the BMP's palette is automatically embedded in the TAB/DAT output.

The upstream `Bitmap/readme.md`, `mksheet.lua`, `lib_spritesheet.lua`, `mkraw.lua`, and `mkfont.lua` are the source references for this pipeline.


### Chunk-mode compatibility is a required per-sheet decision

The existing Lua call sites do not all request the same DAT chunk mode. In particular, the map sheet is currently loaded as:

```lua
self.map:setBlocks(self.gfx:loadSpriteTable("Data", "VBlk-0"))
```

so `complex` defaults to false. The existing `mksheet.lua` / `lib_spritesheet.lua` generator emits complex chunks only; its simple encoder is explicitly TODO. Therefore a generated replacement `VBlk-0.dat` from the stock tool will not be compatible with the current default-false call as-is.

For standalone mode, choose one of these explicit solutions:
1. add a per-sheet chunk-mode setting to the standalone manifest/profile and have `loadSpriteTable()` use it; mark generated replacement sheets as complex;
2. change only the standalone map-sheet load call to pass `true`, leaving the legacy path at `false`;
3. implement and test a simple-chunk encoder in the asset build tools.

Option 1 is the cleanest for a complete package because other original sheets also have call sites with implicit/default chunk mode. The manifest must state chunk mode for every replacement TAB/DAT pair. Do not assume all sheets can be switched globally without preserving legacy compatibility.
