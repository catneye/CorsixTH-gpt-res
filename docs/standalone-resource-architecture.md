# Standalone resource package: architecture proposal

Status: design derived from the static source audit. This is not an engine implementation and does not claim that a standalone build is already possible.

## 1. Objective and boundary

The target is a CorsixTH distribution that can start and play without any Theme Hospital installation or original Theme Hospital resource files. All visible Theme Hospital art is to be replaced, including map ground, walls, decorations, objects, machines, people, cursors, and screens. Sound, music, movies, levels, campaigns, and language data must also be considered so that the package is genuinely independent rather than merely visually reskinned.

CorsixTH-owned UI assets and the compiled-in bootstrap font are a separate resource family. They can remain CorsixTH assets, but should be shipped explicitly with the standalone package and must not be confused with original Theme Hospital assets.

## 2. Why the current custom graphics mapping is not enough

The current `Graphics:loadAnimations()` flow first loads the original sprite sheet (`VSPR-0.DAT`) and the four original animation tables (`VSTART-1.ANI`, `VFRA-1.ANI`, `VLIST-1.ANI`, `VELE-1.ANI`). It then calls `loadCustom()` for CTHG files listed by `file_mapping.txt`.

That mechanism is append-only. It adds custom animation records to an already-created animation set; it does not replace the original sprite sheet and animation tables or eliminate their dependency. A standalone art profile therefore needs a separate graphics-loading path or a deliberate extension of the animation loader that can construct the complete animation set from replacement data.

The same applies to the map: floor, wall, and decorator IDs are consumed by the native map renderer through a configured sprite sheet. Replacing only the source image files without maintaining the sprite/table/ID relationships will not produce a valid game.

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

CTHG can remain a supported extension format, but the standalone path must not depend on loading original animation tables first. One possible staged route is to define a complete replacement base atlas/table set and use CTHG only for additional animations; another is to add a new native-readable package format. The final choice depends on the exact capabilities of the existing native animation APIs and should be made after a focused audit of those APIs.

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
