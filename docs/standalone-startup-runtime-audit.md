# Standalone startup and runtime resource audit (2026-12-08)

Repository snapshot: `catneye/CorsixTH-gpt-res`, branch `handyman-full-sprite-set`, engine source under `CorsixTH-src/`.

This audit uses the source files currently committed in that branch. It does not claim that the user's local working tree is clean or byte-identical; local uncommitted changes remain outside the repository snapshot unless separately committed.

## 1. Legacy startup gate: original Theme Hospital installation is mandatory outside standalone mode

In `CorsixTH-src/CorsixTH/Lua/app.lua`, `App:init()` calls `checkInstallFolder()` before constructing the graphics system. With `standalone_resources` unset, the legacy return value determines `gfx_set`:

- valid original install: `demo` or `full`
- no valid original install: `base`

When neither a valid legacy install nor a valid standalone pack exists, startup deliberately loads only the base UI, displays the Theme Hospital directory browser, and returns before loading the game systems. A configured standalone pack follows the separate manifest validation path and returns success without probing the original install. In particular, the following are inside the `if good_install_folder then` branch:

- `Graphics:loadAnimations("Data", "V")`
- `AnimationManager`
- ModLoader
- walls, entities, objects, machines, rooms, humanoid actions, diseases, diagnosis
- World and GameUI

Therefore, adding replacement graphics to the existing custom graphics folder cannot by itself make CorsixTH standalone. A separate standalone resource mode must satisfy the startup gate and proceed through normal gameplay initialization without claiming that an original Theme Hospital install exists.

## 2. Original install validation requirements

`App:checkInstallFolder()` currently:

1. Creates `FileSystem` and sets its root to `config.theme_hospital_install`, or searches conventional locations for a Theme Hospital directory.
2. Requires these three files:
   - `Data/VBlk-0.tab`
   - `Levels/Level.L1`
   - `QData/SPointer.dat`
3. Detects demo data by reading `DataM/Demo.dat`.
4. Runs optional file-size/corruption checks on selected movie/map/button files.
5. Reads `QData/Font00V.dat` and uses its CRC32 to choose `mik` versus `cp437` charset.

A standalone mode needs its own resource validation and font/charset policy. It must not route through the original-install directory chooser or infer demo/full status from Theme Hospital files. The size checks are validation only, but the three-file gate and Font00V CRC are hard startup dependencies today.

## 3. Graphics startup has two distinct layers

`Graphics:Graphics()` always loads CorsixTH's own Bitmap palettes first. It then loads original Theme Hospital palettes according to `gfx_set`. For `full`, this includes additional QData palettes.

When `use_new_graphics` is enabled, it reads `file_mapping.txt` from `new_graphics_folder` (or the engine's default Graphics folder). This mapping is an additional custom-animation list.

`Graphics:loadAnimations(dir, prefix)` currently always:
1. loads `VSPR-0.DAT/.TAB`;
2. loads `VSTART-1.ANI`, `VFRA-1.ANI`, `VLIST-1.ANI`, `VELE-1.ANI`;
3. appends custom CTHG resources from the mapping.

Thus CTHG is not yet a standalone replacement for the base animation system. Standalone animation loading needs a separate path that creates an animation manager without the original sheet/ANI tables and ensures all animation IDs referenced by Lua definitions are supplied/remapped.

## 4. Resource access surfaces that a standalone pack must cover

### Central FileSystem / App readers
- `App:readDataFile()` dispatches `Bitmap` to `readBitmapDataFile()`, `Levels` to `readMapDataFile()`, and other paths to `self.fs:readContents()`; RNC decompression is applied where appropriate.
- `App:readBitmapDataFile()` reads directly from `getBitmapDir()` with `io.open`, bypassing `self.fs`.
- `App:readMapDataFile()` reads full paths directly with `io.open`, otherwise reads relative to `Levels` through `self.fs`.
- `FileSystem` provides `listFiles`, `readContents`, `fileExists`, `fileSize`, and `fileUri`; it can read a physical directory or ISO provider. It does not currently implement a layered replacement/overlay filesystem.

### Direct filesystem consumers
- `Graphics:loadFontFile()` uses `lfs.attributes` and `io.open` for external TTF fonts.
- Custom animation files in `Graphics:loadAnimations()` are opened with `io.open` using paths under `new_graphics_folder`.
- `App:loadLuaFolder()` enumerates the engine's Lua source directory with `lfs.dir`; this is code discovery, not game data.
- Campaign and level descriptors use `loadfile_envcall` / `io.open` and search campaign/level directories through `App:_checkOrFind()`.
- Movie discovery enumerates `Anims` and `Intro` through `self.app.fs:listFiles()`, then passes file URIs to the native movie player.
- Audio music discovery enumerates `Sound/Midi` through `self.app.fs:listFiles()`, unless the user configured an external music directory.
- Speech/SFX archive loading reads `Sound/Data/Sound-<n>.dat` directly through `self.app.fs:readContents()`, not `App:readDataFile()`.

### Native code
The fixed native filename found by the audited source search is `VBLK-0.TAB` in `iso_fs.cpp`, used as the signature marker for recognizing a Theme Hospital ISO directory. This is format detection, not a separate runtime resource load. The native sound and animation decoders consume byte buffers passed from Lua; the filename selection is performed in Lua.

## 5. Maps and campaigns

The original campaign path uses Theme Hospital binary map files and difficulty data:
- `Levels/Level.L1` ... `Level.L12` (map data)
- `EASY00.SAM` / `FULL00.SAM` / `HARD00.SAM`
- corresponding difficulty-level `EASY01.SAM` ... `EASY12.SAM`, etc.
- CorsixTH compatibility overlays `Levels/original05.level`, `original07.level`, `original08.level`, `original11.level`, `original12.level`.

Custom campaigns use `.campaign`, `.level`, and map files. A complete standalone distribution can use a wholly custom campaign and maps, but must also ensure the initial menu and any default/new-game path do not force the original campaign route.

## 6. Original implementation consequence / recommended order (historical baseline)

The next engine implementation should be an explicit standalone resource profile, not a blanket change to existing legacy behavior:

1. Add an explicit standalone resource root/profile and a separate validation path.
2. Let startup continue into gameplay initialization in standalone mode without setting `using_demo_files`.
3. Give `Graphics` a standalone branch that does not eagerly load Theme Hospital palettes, sheets, or ANI tables.
4. Define the replacement resource manifest (static sheets, palettes, animation data, fonts, UI assets, maps, audio, movies).
5. Route ordinary data, Bitmap data, maps, direct audio archive reads, and movie enumeration/URIs through a consistent resource abstraction; keep user save/config/log directories outside it.
6. Supply a custom default campaign/map set and migrate sprite/tile IDs with the replacement assets.
7. Test startup first without Theme Hospital data, then menu, new game, gameplay, save/load, audio, and movie paths.

Do not change the default legacy profile while introducing this mode. Preserve compatibility with existing Theme Hospital installations and mods.

## 7. Known limitations

- The committed source snapshot's exact relationship to the user's local commit `e659ffe92ae0307f80fa3d32892d0f9daf75cacf` has not been independently proven by Git metadata. The user-provided local output remains authoritative for local uncommitted changes.
- The demo runtime trace is not a full-game trace. It does not establish that assets absent from that session are unused.
- The standalone resource manifest and full asset inventory are not complete yet.


## 8. Additional UI and new-game dependencies found in Lua

- `UI:UI(app, minimal)` uses the built-in CorsixTH font only for the minimal UI. Normal UI loads original `QData/Pref01V.pal` and `QData/Font00V`.
- `UI:setMenuBackground()` loads CorsixTH-owned `Bitmap/mainmenu480/720/1080` raw bitmap assets. These are already separate from Theme Hospital resources and can remain as a temporary bootstrap/menu theme or be replaced later.
- `World:newFloatingDollarSign()` loads original `Data/Money01V` sprite sheet. This is a gameplay asset dependency, not just a menu dependency.
- `Strings:init()` enumerates CorsixTH's own `Lua/languages` folder; language Lua files are application resources. `LoadStrings()` then loads original binary language string data through `App:readDataFile(filename)`. Standalone needs replacement string tables or a defined new string format; language Lua files alone are not sufficient.
- `App:initLanguage()` derives the selected speech archive from the language data and calls `Audio:initSpeech()`. The sound archive dependency is therefore selected by the language configuration, with fallback to `Sound-0.dat` in the legacy profile.
- In legacy mode, `UINewGame` checks for `Levels/Easy01.SAM` and `Levels/Hard01.SAM`, then starts numeric original level 1 and assigns `TH.campaign` for progression. In standalone mode, its `startGame()` branch instead calls `loadCampaign()` with the manifest's `default_campaign`, bypassing the original numeric campaign path. The SAM probes may simply yield the medium-difficulty option when those files are absent.
- The custom-campaign browser is already capable of discovering campaign descriptors from the engine campaign directory and user campaign directory. This is a viable basis for standalone campaign discovery, but the default New Game action is still hard-wired to the original campaign.

These callsites expand the replacement inventory beyond world sprites: UI font/palette, money graphics, binary language strings, speech archive selection, difficulty discovery, and the default campaign launch path must all be addressed.


## 9. Animation IDs are a code-level dependency, not just a file dependency

The object definitions in `Lua/objects` contain many numeric references such as `build_preview_animation`, `idle_animations`, `usage_animations`, `multi_usage_animations`, and `crashed_animation`. Examples in the audited source include analyser, autopsy, bed, bench, bin, bookcase, cabinet, chair, computer, console, couch, crash trolley, desk, and doors.

These numbers refer to the legacy animation table's numeric ID space. A fresh CTHG-only animation manager does not automatically preserve those IDs: its animation records are loaded from the CTHG payload, and IDs are determined by the records actually present. Consequently, merely skipping the original VSPR/ANI files and loading the current Handyman CTHG would leave most existing object and humanoid definitions pointing at missing or unrelated animation IDs.

The standalone asset design must choose one of two explicit strategies:

1. **Compatibility ID map:** define a complete stable mapping from every legacy animation ID referenced by Lua to a named/new CTHG animation, and resolve those IDs before runtime use; or
2. **Lua definition migration:** replace numeric references throughout object, humanoid, action, room, and other definitions with named animation identifiers or IDs allocated from a generated manifest.

The same issue exists for static sprite indices and map tile indices: the current VSPR/VBLK sheets and their numeric indices are a contract with the Lua definitions and map data. Replacing the art while retaining IDs is possible only if the replacement sheet preserves the required index semantics; otherwise all dependent definitions/maps must be migrated together.

This is a blocking design decision for the standalone animation and static-graphics pipeline. It must be resolved before treating any replacement CTHG/static sheet as complete.


## 11. Standalone engine implementation update (2026-12-08)

The following engine changes are now committed in this branch:

- Config adds standalone_resources.
- App:checkStandaloneResourceFolder() roots FileSystem at the selected pack, reads corsixth-standalone.txt, validates format_version, charset, default_campaign, and legacy_animation_count, checks boot-critical Data/QData resources and pack-owned CTHG files, and supplies standalone campaign/level/graphics paths.
- Graphics:loadAnimations() skips VSPR-0 and the four original ANI files in standalone mode. It loads CTHG files from the pack's own Graphics/file_mapping.txt.
- CTHG mapping order is significant and now consumed with ipairs. The first file reserves legacy animation IDs 0–5191; subsequent files append named animations.
- The loader verifies that the final reserved named animation resolves to the declared final legacy ID.
- Graphics:loadSpriteTable() forces complex DAT/TAB decoding for standalone sheets. Legacy mode retains its original complex argument.
- New Game starts the manifest's custom default campaign; campaign and custom-level browsers include the pack's directories.

The generated index builder is resources/build-legacy-animation-index.py. It creates 5192 one-frame transparent CTHG animations named gpt_legacy_00000 through gpt_legacy_05191. The Handyman builder now also writes a copy of handyman.cthg into resources/standalone-pack/Graphics/build. The standalone mapping lists the legacy index first and Handyman second.

This is source-level implementation only. The generated CTHG binaries and all static/map/text assets are still incomplete, and the standalone launch has not yet been attempted. The next actual game launch should occur only after the standalone pack passes its file validator.


- The standalone manifest supports font_mode=builtin (default) or bitmap. builtin reuses the CorsixTH-embedded CP437 font sheet for all loadFontAndSpriteTable() roles, so the pack does not need any QData/Font*.DAT/.TAB files. bitmap mode retains the replacement QData font-sheet path and requires the complete runtime font list.

- strings_mode=lua replaces the Lang-0.dat read in Strings:load() with the pack-owned Lua/standalone_strings.lua table. The first table contains placeholders matching the legacy numeric sections; it is a bootstrap data set, not final authored text.

## 12. Standalone campaign/level path resolution correction (2026-12-08)

A follow-up call-site check found that the standalone root paths were already stored by
`App:checkStandaloneResourceFolder()`, and the custom campaign/game browsers already
enumerated them, but `App:_checkOrFind()` did not search either standalone directory.
A campaign could therefore be discovered and its descriptor opened while a referenced
level or map stored in the pack's top-level `Campaigns/` or `Levels/` directory failed
to resolve.

The search order now includes, after the campaign-specific and user directories and
before the engine's bundled content directories:

- the standalone campaign directory plus any relative subfolder;
- the standalone campaign directory itself;
- the standalone level directory.

This is committed in the same branch as the imported engine snapshot. It affects
standalone path resolution only; legacy search paths retain their order. This is a
source-level correction and still requires the eventual runtime test with a real
standalone pack.

## 13. Language-mode validation and optional directory guards (2026-12-08)

A validator inconsistency was found in the standalone manifest path. The manifest defaults
to `strings_mode=lua`, and `Strings:load()` then reads the pack-owned
`Lua/standalone_strings.lua`; nevertheless, `Data/Lang-0.dat` was also listed
unconditionally among required files. That made the default Lua-string profile still
depend on a legacy binary language file. The unconditional entry has been removed:
`Lang-0.dat` is now required only for `strings_mode=legacy`, while
`Lua/standalone_strings.lua` is required for `strings_mode=lua`.

The current standalone string table is a structural placeholder, not finished game text.
It contains generic generated labels and placeholder room/staff descriptions; it is
sufficient only as a development scaffold until the actual UI/game text is authored and
validated.

Two optional-directory failure cases were also guarded:
- the custom-campaign browser now skips a configured campaign search directory if it is
  absent;
- the custom-game browser now skips the standalone `Levels/` directory if the pack
  stores its levels elsewhere or omits that optional directory.

Together with the previous `App:_checkOrFind()` correction, standalone campaign and map
files can be resolved from the pack's Campaigns/ and Levels/ roots without requiring
both directories to exist in every layout. These are source-level fixes; the runtime
acceptance test remains pending.

## 14. Current pack readiness gate (2026-12-08)

The repository tree has since advanced beyond the initial four-file workspace.
It now contains the standalone manifest, a default campaign descriptor, a custom level
descriptor, and a binary map copied from CorsixTH's own `Levels/Example.map` (the two
map blobs have the same Git blob SHA). The pack also contains its campaign README,
standalone string-table scaffold, CTHG mapping, and generated legacy animation index.

The validator still cannot pass: the standalone Handyman CTHG binary and the required
Data/QData static sheets and palettes are not yet present. The default campaign/map
path is now represented, but it does not yet make the pack bootable. Do not spend a
runtime launch until the static resource set and both mapped CTHG binaries exist.

The next launch checkpoint remains a complete bootable slice: manifest, required
static resources/palettes, both mapped CTHG binaries, standalone strings, and the
custom campaign/map. Launch with the original Theme Hospital directory unavailable,
so the test proves the standalone path rather than accidentally using legacy data.



## 8. New Game campaign handoff verified; no main-menu patch needed

A follow-up call-chain review corrected an initial false alarm. The main-menu button opens `UINewGame`; its `startGame()` method already checks `using_standalone_resources` and calls `App:loadCampaign(App.standalone_default_campaign)`. Therefore the manifest campaign is consumed by the existing New Game flow, while retaining the player-name/tutorial UI. A temporary direct-call patch in `main_menu.lua` was reverted; the legacy and standalone menu flows remain unchanged. The campaign handoff is source-verified but not runtime-tested.

## 9. Remaining pre-launch gates

The checked-in standalone pack is a build workspace, not yet a complete runtime package. Its tracked tree currently contains the manifest, campaign/map, Lua string table, file mapping, and legacy CTHG index, but not the generated `Data/` and `QData/` runtime assets or `Graphics/build/handyman.cthg`. The one-command builder is intended to generate these files. The validator explicitly checks the static sheets, palettes, raw images, ghost data, and both CTHG payloads. Do not configure this workspace for a game launch until the builder succeeds and all validator requirements are present.

The builder's VBlk path deliberately emits complex sprite-sheet encoding, and the standalone loader forces `complex=true` for standalone sprite tables. This is internally consistent at the current source level. Runtime validation is still required for the native DAT/TAB decoder and for actual map rendering.

The standalone New Game handoff is implemented in `CorsixTH/Lua/dialogs/resizables/new_game.lua`, not in the main-menu handler: `UINewGame:startGame()` dispatches to the manifest campaign before reaching the legacy numeric level 1 path. This preserves the normal New Game dialog and its player-name/tutorial controls.


## 10. Campaign launch path and optional movies

The full New Game path is now source-verified:

1. Main menu opens `UINewGame`.
2. `UINewGame:startGame()` detects `using_standalone_resources` and calls `App:loadCampaign(standalone_default_campaign)` instead of numeric Theme Hospital level 1.
3. `App:loadCampaign()` reads the manifest-selected campaign, resolves its first `.level` relative to the campaign directory, resolves its `.map` in the same standalone campaign directory, reads that map, and calls the normal custom-level loader.
4. `App:_checkOrFind()` includes the standalone campaign and level roots in its search paths.

The standalone `default.campaign` -> `example.level` -> `Example.map` chain is therefore structurally consistent with the loader. This is static source inspection only; it does not prove that the binary map is accepted by the native map decoder or that the map's gameplay configuration is valid.

Movie startup does not require Theme Hospital movie files: `MoviePlayer:init()` tolerates missing `Anims/` and `Intro/` directories, and only records discovered movies. The standalone campaign sets `movie = false`, and the custom-campaign New Game path does not need the original level-advance movie. Movie assets can remain absent for the first playable bootstrap.

The New Game dialog itself still probes `Levels/Easy01.SAM` and `Levels/Hard01.SAM` to decide which legacy difficulty options to display. In a standalone pack those probes simply return false; the dialog retains its single default difficulty option, and its standalone start handler ignores that legacy difficulty and loads the manifest campaign.


## 11. Movie-player startup had an unconditional legacy bitmap-font dependency

The initial audit had incorrectly treated movie assets as fully optional after confirming that missing movie directories were tolerated. A deeper call-chain review found that `MoviePlayer:init()` unconditionally loaded `QData/Font39V` and `QData/Font40V` before scanning for movies. The standalone manifest selects `font_mode=builtin`, and the standalone asset builder does not generate those legacy bitmap fonts. Thus the first standalone startup would fail in movie-player initialization despite having no movies and despite the validator passing.

Fixed in `CorsixTH/Lua/movie_player.lua`: scan the `Anims/` directory first, then load the two lose-overlay fonts only if at least one lose movie was actually discovered. Packs without lose movies no longer require those original font sheets. Existing installations with lose movies retain the original behavior. This is a source-level fix, not yet compiled or runtime-tested.


## 12. Conditional validation for optional lose movies

After making lose-overlay fonts lazy, the standalone validator now mirrors the runtime condition: it scans an optional `Anims/` directory and adds `QData/Font39V` and `QData/Font40V` DAT/TAB to the required-file list only when a `LOSE<n>.*` movie is present. This prevents both false failures for a movie-free standalone pack and late graphics-loader failures for a pack that includes lose movies without their overlay fonts.


## 13. Standalone packs must be extracted directories

The standalone loader uses `FileSystem` for packed resource reads, but campaign and level definitions are opened with host `loadfile`/`io.open`; CTHG mappings and Lua strings also use direct host I/O. Allowing an ISO-backed `FileSystem:setRoot()` here could pass manifest/resource validation but fail later when the game opens its campaign. The validator now requires the standalone root to be a real directory and includes the manifest's `default_campaign` file in the direct-I/O accessibility check. The documented pack workflow is therefore explicitly extracted-directory based.
