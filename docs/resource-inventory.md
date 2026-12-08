# CorsixTH resource inventory

Status: source audit of the current CorsixTH engine tree (Lua runtime and relevant C++ bindings), cross-checked against the HOSP directory list. This is an inventory of resources the current engine can load or directly depends on, not a byte-for-byte catalogue of every file on a Theme Hospital disc.

Target project: make CorsixTH run without an original Theme Hospital resource directory. Original game assets must be replaced with independently created assets or with data authored for CorsixTH. Do not copy original game assets into this repository.

## 1. Loading architecture and replacement implications

### 1.1 Main file access

- `App:readDataFile(dir, filename)` in `CorsixTH/Lua/app.lua` reads from the configured Theme Hospital filesystem for ordinary directories, decompresses RNC files, and dispatches special cases:
  - `Bitmap` -> `App:readBitmapDataFile`, resolved from CorsixTH's bitmap directory.
  - `Levels` -> `App:readMapDataFile`, which accepts either an external path or a filename under the configured `Levels` directory.
- `FileSystem:readContents` in `CorsixTH/Lua/filesystem.lua` reads from a physical directory or an ISO provider. It is not currently a general override/overlay system.
- Graphics loaders in `CorsixTH/Lua/graphics.lua` call `readDataFile` for palettes, sprite tables, raw indexed bitmaps and ghost data.
- `Graphics:loadAnimations("Data", "V")` loads `VSPR-0.DAT/.TAB` and four animation tables, then appends any CTHG resources listed in `file_mapping.txt`. The current custom graphics mapping is append-only; it does not replace the original sprite sheet or animation tables.
- Audio reads sound archives and MIDI directly through `app.fs`, bypassing `Graphics` and `App:readDataFile`.
- Movies are discovered by listing `Anims` and `Intro` directories, then passed to the native movie player by file URI.
- Original campaign maps and difficulty configuration are loaded through the level loader.

**Architecture conclusion:** a central resource overlay can simplify replacement of ordinary data files, but it must also cover the direct filesystem users (audio, movie discovery, level discovery/checks). A format adapter or new loader is still needed for new image, animation, sound and video formats. Replacing only `file_mapping.txt` is insufficient.

## 2. Original graphics: runtime dependencies

### 2.1 Data directory

| Resource | Files | Consumer / purpose | Loading condition |
|---|---|---|---|
| Main palette | `Data/MPalette.dat` | Main sprite palette, cursor palette and generated greyscale ghost palette | Loaded eagerly for demo/full graphics |
| Map block sheet | `Data/VBLK-0.DAT`, `.TAB` | Ground tiles, walls and map blocks | Loaded when a map is installed |
| Main entity sheet | `Data/VSPR-0.DAT`, `.TAB` | Humanoids, objects and machine animation frames | Loaded when original animation set is initialised |
| Animation tables | `Data/VSTART-1.ANI`, `VFRA-1.ANI`, `VLIST-1.ANI`, `VELE-1.ANI` | Animation starts, frames, lists and elements for prefix `V` | Loaded with the main animation set |
| Bottom panel | `Data/PANEL02V.DAT`, `.TAB` | In-game bottom panel, adviser/message UI | Lazy |
| Menu pull-down | `Data/PULLDV.DAT`, `.TAB` | Main menu/drop-down UI | Lazy |
| Information pull-down | `Data/PULLDV.DAT`, `.TAB` | Information dialog panel (case variation in code is normalised by FileSystem) | Lazy |
| Watch | `Data/WATCH01V.DAT`, `.TAB` | In-game timer/watch | Lazy |
| Money | `Data/MONEY01V.DAT`, `.TAB` | Banknote/money display; alternate palette for insurance | Lazy |
| Mouse pointer | `Data/MPOINTER.DAT`, `.TAB` | Main cursor set | Loaded when cursor IDs use the Data cursor sheet |

Note: the HOSP catalogue lists `PULLDV` and the engine requests both `PullDV` and `PulldV` in different dialogs. The filesystem normalises case, so these refer to the same case-insensitive file.

### 2.2 QData sprite sheets

These are sprite tables loaded by current Lua runtime call sites. Each table normally consists of a `.DAT` image-data file and a `.TAB` sprite index.

| Resource family | Files | Consumer / purpose |
|---|---|---|
| Cursor sheet | `QData/SPOINTER.DAT/.TAB` | Additional cursor set; explicitly checked by install validation |
| Staff portraits | `QData/FACE01V.DAT` | Raw indexed image, 65 px wide x 1350 px high; used in hire/staff dialogs |
| Awards | `QData/AWARD03V.DAT/.TAB` | Award/trophy screen widgets |
| Bank | `QData/BANK02V.DAT/.TAB` | Bank screen widgets |
| Drug casebook | `QData/DRUGN02V.DAT/.TAB` | Drug casebook widgets |
| Fax | `QData/FAX02V.DAT/.TAB` | Fax/letter widgets |
| Graphs | `QData/GRAPH02V.DAT/.TAB` | Graph screen widgets |
| Letter | `QData/LETTR02V.DAT/.TAB` | Win-level letter buttons |
| Policy | `QData/POL02V.DAT/.TAB` | Hospital policy widgets |
| Progress report | `QData/REP02V.DAT/.TAB` | Progress report goal icons/widgets |
| Research | `QData/RES02V.DAT/.TAB` | Research policy widgets |
| Staff management | `QData/STAFF02V.DAT/.TAB` | Staff management widgets |
| Town map | `QData/TOWN02V.DAT/.TAB` | Town map widgets |
| Dialog panels | `QData/REQ00V`, `REQ01V`, `REQ02V`, `REQ03V`, `REQ04V`, `REQ05V`, `REQ06V`, `REQ09V`, `REQ10V`, `REQ11V`, `REQ12V`, `REQ13V` (`.DAT/.TAB` pairs) | Staff, patient, machine, confirmation, placement, queue, build-room, corridor, hire, staff-rise and jukebox windows |
| Fonts | `QData/FONT00V`, `FONT01V`, `FONT02V`, `FONT04V`, `FONT05V`, `FONT09V`, `FONT16V`, `FONT18V`, `FONT19V`, `FONT24V`, `FONT25V`, `FONT26V`, `FONT31V`, `FONT34V`, `FONT35V`, `FONT36V`, `FONT37V`, `FONT38V`, `FONT39V`, `FONT40V`, `FONT43V`, `FONT44V`, `FONT45V`, `FONT46V`, `FONT47V`, `FONT50V`, `FONT51V`, `FONT60V`, `FONT74V`, `FONT100V`, `FONT101V`, `FONT102V`, `FONT105V`, `FONT106V`, `FONT110V`, `FONT111V`, `FONT112V`, `FONT113V`, `FONT115V`, `FONT120V`, `FONT121V`, `FONT122V`, `FONT124V`, `FONT250V`, `FONT500V`, `FONT501V`, `FONT502V` (`.DAT/.TAB` pairs) | Menu, dialogs, fullscreen screens, staff portraits and movie text |

The list above is derived from current `loadSpriteTable` / `loadFontAndSpriteTable` call sites. Font files are lazy-loaded, but `Font00V.DAT` is also read during install validation to determine the original character set.

### 2.3 QData raw backgrounds

These are loaded by `Graphics:loadRaw` as 640x480 indexed bitmaps, except where noted.

| Files | Screen / use |
|---|---|
| `QData/LOAD01V.DAT` | Loading screen |
| `QData/AWARD01V.DAT`, `AWARD02V.DAT` | Awards/statistics backgrounds |
| `QData/BANK01V.DAT` | Bank screen |
| `QData/DRUGN01V.DAT` | Drug casebook |
| `QData/FAX01V.DAT` | Fax machine |
| `QData/GRAPH01V.DAT` | Graphs |
| `QData/POL01V.DAT` | Hospital policy |
| `QData/REP01V.DAT` | Progress report |
| `QData/RES01V.DAT` | Research policy |
| `QData/STAFF01V.DAT` | Staff management |
| `QData/STAT01V.DAT` | Bank statistics |
| `QData/TOWN01V.DAT` | Town map |
| `QData/FACE01V.DAT` | Staff portrait parts; 65 x 1350, not a 640x480 screen |

### 2.4 Palettes loaded by Graphics

Palettes are loaded eagerly in `Graphics:_loadPalettes`, according to the selected graphics set. A full-game run therefore needs all full-set palette files even if some screens are opened rarely.

**Always loaded from CorsixTH Bitmap:**
- `Bitmap/bootstrap_font.pal`
- `Bitmap/lose.pl8`
- `Bitmap/winlevel.pl8`
- `Bitmap/tree_ctrl.pal`

**Demo and full graphics sets:**
- `Data/MPalette.dat`
- `QData/AREA01V.PAL`
- `QData/AWARD01V.PAL`
- `QData/AWARD02V.PAL`
- `QData/BID01V.PAL`
- `QData/BRIEF01V.PAL`
- `QData/CRED01V.PAL`
- `QData/FAME01V.PAL`
- `QData/FAX01V.PAL`
- `QData/LOAD01V.PAL`
- `QData/MAIN01M.PAL`
- `QData/PREF01V.PAL`
- `QData/SCORE01V.PAL`

**Additional full-game palettes:**
- `QData/BANK01V.PAL`
- `QData/DRUGN01V.PAL`
- `QData/GRAPH01V.PAL`
- `QData/POL01V.PAL`
- `QData/REP01V.PAL`
- `QData/RES01V.PAL`
- `QData/STAFF01V.PAL`
- `QData/STAT01V.PAL`
- `QData/TITLE01V.PAL`
- `QData/TOWN01V.PAL`

Some palette/background families appear in the HOSP catalogue as unused or possibly unused. They are nevertheless read during full-set Graphics initialisation, so the current implementation still requires them unless that eager-loading code is changed. The HOSP catalogue also marks a much larger set of bitmap fonts as used than the subset directly visible in simple literal call-site searches; the expanded font list above preserves the full catalogue's used-font families. Exact per-screen lazy usage should be validated by runtime tracing.

### 2.5 Ghost / placement palettes

- `QData/GHOST1.DAT`: loaded by `Graphics:loadGhost` and used to set a red ghost palette on wall, door and window blueprints (animation IDs 124, 126 and 130).
- `Data/MPalette.dat`: also used to derive greyscale ghost palettes for placement previews.
- `QData/GHOST66.DAT`: the HOSP directory catalogue marks this as used for in-game shadow casting. The focused source audit found the exact-name load only in AnimView; the game-side native shadow calculation derives shadows from map layers and neighbours without reading this file. Keep the catalogue claim unresolved, but do not require GHOST66.DAT in the current standalone runtime manifest.
- `QData/GHOST2.DAT`: listed in HOSP and loaded by the separate AnimView utility; no current game-runtime call site found.

## 3. CorsixTH-owned Bitmap resources

These are not Theme Hospital assets. They are already authored/maintained in the CorsixTH source tree and must be retained or replaced by equivalent new CorsixTH resources.

### 3.1 Generated sheets and palettes

- `Bitmap/aux_ui.DAT`, `aux_ui.TAB`: custom sprite sheet containing:
  - build-room dialog close button;
  - map cell outline;
  - debug overlays for passable/buildable/hospital/travel directions;
  - fullscreen border pieces.
- `Bitmap/tree_ctrl.DAT`, `tree_ctrl.TAB`, `tree_ctrl.PAL`: tree-control UI sprites.
- `Bitmap/bootstrap_font.PAL`: palette loaded by Graphics.
- `Bitmap/lose.PL8`, `winlevel.PL8`: palettes used by game-over and win-level text.

The source BMPs used to generate `aux_ui` include `build_room_dialog_close.bmp`, `map_cell_outline.bmp`, `flag_*.bmp` and `fullscreen_border_*.bmp`. They are build inputs, not separate runtime resources.

### 3.2 Built-in font

- `TH.GetBuiltinFont()` returns embedded `bootstrap_font.dat`, `bootstrap_font.tab` and palette byte arrays compiled into `CorsixTH/Src/bootstrap.cpp` by `Bitmap/mkbootstrap.lua`.
- This font is available before original game graphics are loaded. The embedded font should remain independent of Theme Hospital.

### 3.3 Main menu backgrounds

- PNGs are discovered dynamically in `Bitmap` using `mainmenu_<option>_<width>_<height>.png`.
- Current source tree contains `mainmenu_1_640_480.png`, `mainmenu_1_1280_720.png` and `mainmenu_1_1920_1080.png`.
- These are CorsixTH-owned assets and should be replaced/extended with original artwork if the project wants a fully new visual identity.

## 4. Text and language resources

- `Data/LANG-0.DAT` through `LANG-6.DAT` are loaded by `TH.LoadStrings` through `original_strings.lua`.
- Language indexes are 0 English, 1 French, 2 German, 3 Italian, 4 Spanish, 5 Swedish, 6 Japanese (the HOSP catalogue itself lists the first six; Japanese support is in the current CorsixTH language script).
- Current language scripts that explicitly inherit `original_strings`: English (0), French (1), German (2), Italian (3), Spanish (4), Swedish (5), Japanese (6). Russian inherits English, so the English original-string base is in its inheritance chain.
- Most other translations are based on CorsixTH language files and do not necessarily need an original LANG file.
- The original language table also provides the selected speech archive name `Sound-<n>.dat`.

Replacement choices: author all required strings in CorsixTH language files and remove the original string-table fallback, or provide a new independent string data format and loader. Do not assume that replacing only Russian strings removes the English inherited base.

## 5. Maps and campaign configuration

### 5.1 Original map files

- `Levels/LEVEL.L1` through `LEVEL.L12`: original campaign map geometry.
- The runtime uses `Level.L<n>` when loading a numbered original campaign level.
- `Level.L13` and `Level.L14` are rat levels marked not currently used by CorsixTH; multiplayer maps `L20`–`L44` are also not currently used by the engine's supported single-player campaign.

### 5.2 Difficulty / campaign SAM data

For each of the three difficulties, the original campaign loader reads a base file and the matching level file:
- `EASY00.SAM` + `EASY01.SAM` ... `EASY12.SAM`
- `FULL00.SAM` + `FULL01.SAM` ... `FULL12.SAM`
- `HARD00.SAM` + `HARD01.SAM` ... `HARD12.SAM`

The engine loads the selected difficulty's base `00.SAM`, then the selected level's `.SAM`. CorsixTH additionally overlays its own `Levels/original05.level`, `original07.level`, `original08.level`, `original11.level` and `original12.level` where present.

For a fully independent game, the original `.L*` maps and `.SAM` configuration must be replaced with new maps and CorsixTH-native `.level` configurations/campaign definitions. This can be done without preserving the original binary map formats if the game ships only custom campaigns.

### 5.3 Startup validation dependencies

`App:checkInstallFolder` currently checks:
- `Data/VBlk-0.tab`
- `Levels/Level.L1`
- `QData/SPointer.dat`

It also reads `QData/Font00V.dat` to determine the original character set. It checks for `DataM/Demo.dat` to identify demo data. These checks are implementation dependencies, not fundamental requirements for a new independent resource system; they must be revised when the original data root is removed.

## 6. Sound and music

### 6.1 Speech and sound effects archive

- `Sound/Data/SOUND-0.DAT` through `SOUND-5.DAT` are language-specific sound archives.
- `Audio:initSpeech` reads the selected archive directly with `app.fs:readContents("Sound", "Data", file)`; if a selected non-English archive is missing, it may fall back to `Sound-0.dat`.
- The archive contains sound effects and speech entries addressed by names inside the archive.
- Sound is optional at runtime if audio is disabled or unavailable, but it is required to reproduce the original audio experience. For independence, replace it with a new archive or loose-file audio system and update the direct filesystem path in `audio.lua`.

### 6.2 Original music

Current HOSP music files listed as used:
- `Sound/Midi/ATLANTIS.XMI`
- `Sound/Midi/CANDY.XMI`
- `Sound/Midi/DOCTOR.XMI`
- `Sound/Midi/FORTUNE.XMI`
- `Sound/Midi/MEND.XMI`
- `Sound/Midi/NIGHTSH.XMI`
- `Sound/Midi/SIXSEVEN.XMI`
- `Sound/Midi/STEADY.XMI`
- `Sound/Midi/MIDI.TXT` (track titles/order)

The engine scans `Sound/Midi` for supported MIDI/XMI and waveform formats. A user-configured own-music directory overrides/adds waveform files. MIDI playback may require an external SoundFont (SF2/SF3); the SoundFont is not a Theme Hospital asset and is searched in configured, application and OS locations.

## 7. Movies and video

The movie player is initialised only when a valid game data folder is configured. It discovers movies by listing `Anims` and `Intro`, rather than calling `readDataFile`.

### 7.1 Anims directory

Current runtime movie name patterns:
- `Anims/AREA01V.SMK` through `AREA12V.SMK`: level-transition movies.
- `Anims/LOSE1.SMK` through `LOSE6.SMK`: game-over movies.
- `Anims/WINGAME.SMK`: game-complete movie.
- `Anims/WINLEVEL.SMK`: level-complete movie.

The HOSP catalogue marks some of these as optional/not currently used; the movie player recognises the names if present. The application also performs size/corruption checks on selected movie files, but allows missing files in those checks.

### 7.2 Intro directory

- `Intro/INTRO.SM4`: intro movie.
- `Intro/ATTRACT.SMK`: attract/demo movie.

Movie support is conditional on the build having FFmpeg/movie support. For an independent package, replace these with newly authored videos or remove/replace the corresponding movie flow. The movie directory must be included in any overlay/virtual filesystem design because it is enumerated directly.

## 8. HOSP entries not currently confirmed as runtime requirements

The HOSP directory catalogue is useful but not authoritative for the current engine revision. The following items are not loaded by the current runtime call sites found in this audit, or belong to separate tools/unsupported modes:

- `Data/VSTA-0.ANI`: not passed to the current `Graphics:loadAnimations` loader (which reads the four `VSTART/VFRA/VLIST/VELE` files).
- `QData/GHOST2.DAT`, `GHOST66.DAT`: found in AnimView's loader, not the current game runtime.
- `Data/P_COMP.LEX`, `S_COMP.LEX`: the HOSP directory catalogue marks both as used and describes them as related to patient and staff movement. A direct reference was not found in the current Lua/C++ text search, so they must remain unresolved possible runtime dependencies. Do not omit them from a self-contained replacement plan until the movement/pathfinding implementation or a runtime filesystem trace proves they are unused.
- `DataM` / `QDataM` low-resolution sprite families: current runtime uses the V (higher-resolution) set; `DataM/Demo.dat` is only checked as a demo marker. The sprite viewer enumerates these folders for inspection, which is not evidence that the game runtime needs them.
- Unused or unsupported QData families listed by the catalogue include `AREA01V`, `BID01V`, `BRIEF01V`, `CRED01V`, `FAME01V`, `PREF01V`, `SCORE01V`, `STAT02V`, `VER00V`, `MAIN01M/MAIN02M`, and various legacy screen/widget families. Some corresponding palettes are nevertheless loaded eagerly by current Graphics initialisation, as listed above.
- `LEVEL.L13`, `LEVEL.L14`, multiplayer map files and their NET configuration files are not part of the currently supported single-player campaign path.
- Legacy DOS executables, sound drivers, DLLs and installer files in HOSP are not CorsixTH runtime assets.

This section is deliberately conservative: absence of a direct textual reference does not prove that a file is never consumed indirectly by a native library or by a future code path.

## 9. Replacement work packages

| ID | Package | Must replace / provide | Likely implementation |
|---|---|---|---|
| R01 | Map world visuals | VBLK tiles, walls, external windows, ground/grass, map overlays | Replacement TAB/DAT sheet in the existing native format, plus replacement map data and tile-ID definitions; audit hard-coded tile IDs and wall definitions |
| R02 | Entities and animation | VSPR sheet and V animation tables; humanoids, objects, machines, effects | CTHG-only animation manager is technically supported by native loader; bypass original VSPR/ANI loading and remap original numeric animation IDs |
| R03 | Core UI | Panel, pull-down, watch, money, cursor sheets | Replacement TAB/DAT sheets with the existing sprite-table loader; optional later UI decoupling from fixed sprite IDs |
| R04 | Dialogs and fullscreen screens | REQ sheets, QData widget sheets, backgrounds | Replacement TAB/DAT sheets and raw images at the same virtual paths; optionally decouple layouts from fixed sprite IDs later |
| R05 | Typography and language | Font sheets, original LANG tables, palettes used by fonts | Use bundled/licensed TTF/OTF plus CorsixTH language files; remove original LANG fallback |
| R06 | Staff portraits | FACE01V and palette dependency | Replacement portrait sheet and palette using the existing sprite-table path |
| R07 | Placement previews | GHOST1 and palette-derived ghost variants | Replace required ghost remap data or generate preview tint/shader from replacement sprites; GHOST66 is not confirmed as a game-runtime dependency |
| R08 | Sound effects and speech | SOUND-0..5 archives | New loose audio or independent archive + updated Audio loader |
| R09 | Music | XMI playlist and MIDI.TXT | Original-independent music assets or user music only; decide SoundFont strategy |
| R10 | Campaign/maps | L1-L12 and EASY/FULL/HARD SAM files | New maps and native .level campaign definitions |
| R11 | Movies | Intro, transition, win and lose videos | New videos or remove optional movie sequences |
| R12 | Built-in engine graphics | Bitmap aux_ui, tree_ctrl, palettes, menu PNGs, bootstrap font | Retain and restyle existing CorsixTH-owned assets |

## 10. Source evidence used

Primary code paths:
- `CorsixTH/Lua/app.lua`: `Graphics`/animation initialisation, map sprite setup, startup validation, `readDataFile`, `readMapDataFile`, SoundFont discovery.
- `CorsixTH/Lua/graphics.lua`: palette loading, cursor loading, raw bitmap and sprite-table loading, ghost loading, font loading, animation loading.
- `CorsixTH/Lua/filesystem.lua`: physical/ISO filesystem abstraction.
- `CorsixTH/Lua/audio.lua`: MIDI directory scan and direct sound archive loading.
- `CorsixTH/Lua/strings.lua`, `CorsixTH/Lua/languages/original_strings.lua`: original string table loading.
- `CorsixTH/Lua/map.lua`: original map and SAM configuration loading.
- `CorsixTH/Lua/movie_player.lua`: movie discovery.
- `CorsixTH/Src/bootstrap.cpp`: compiled-in bootstrap font.
- `CorsixTH/Bitmap/readme.md`: CorsixTH-owned bitmap resources.
- `CorsixTH/Lua/dialogs/*.lua` and `dialogs/fullscreen/*.lua`: lazy UI sprite/background/font consumers.

Reference catalogue:
- CorsixTH Wiki, HOSP directory list (last modified 2025-09-30): https://github.com/CorsixTH/CorsixTH/wiki/HOSP-directory-list
- CorsixTH Wiki, Getting Started: https://github.com/CorsixTH/CorsixTH/wiki/Getting-Started

## 11. Final static-I/O audit and remaining scope

A repository-wide search was made for Lua `io.open`, `lfs.dir`, `readContents`, `fileUri`, and C++ `fopen` / image loading entry points.

Direct filesystem operations that are relevant to resource delivery:
- `audio.lua`: enumerates `Sound/Midi`, reads `MIDI.TXT`, reads `Sound/Data/Sound-<n>.dat`; optional user music is read from the configured external music directory.
- `movie_player.lua`: enumerates `Anims` and `Intro`, then creates file URIs for movie playback.
- `graphics.lua`: opens custom TTF font paths and custom CTHG files directly; original palette/sprite/raw/ghost resources go through `App:readDataFile`.
- `ui.lua`: enumerates CorsixTH's `Bitmap` directory for `mainmenu_<option>_<width>_<height>.png`.
- `strings.lua`: enumerates CorsixTH's own `Lua/languages` scripts.
- `map.lua` / app campaign dialogs: read original or custom map/configuration files from `Levels`, and allow user-supplied paths.
- `persistance.lua`: reads savegames; these are user data, not original game resources.
- `config_finder.lua`, `utility.lua`, app logging and update dialogs: read settings, Lua configuration, logs or downloaded metadata; not Theme Hospital art/data.
- C++ `iso_fs.cpp` reads the ISO container; `persist_lua.cpp` handles save/persistence files. C++ bootstrap font data is compiled into `Src/bootstrap.cpp`. No additional hard-coded Theme Hospital graphics/audio filename was found in the searched native loading paths.

This closes the static audit of the main file-loading paths in the inspected upstream source tree. The following are the only outstanding checks before calling the inventory byte-complete for a particular build:
1. Compare against the exact local engine revision used by the user's build (local unpushed changes cannot be inspected through the public upstream repository).
2. Run a full game session with a filesystem trace and visit each optional UI screen, because lazy-loaded resources are only requested when their feature is opened.
3. If the goal includes replacing every visual element, inspect hard-coded numeric animation/sprite IDs and wall/tile IDs as well as file dependencies; those IDs define semantic content but do not introduce additional external files.

### Confirmed native-code findings

- `CorsixTH/Src/iso_fs.cpp`: identifies a Theme Hospital ISO data directory by searching for `VBLK-0.TAB`. A new resource package should not use the legacy ISO detection path; the engine should accept its own package root/provider explicitly.
- `CorsixTH/Src/bootstrap.cpp` / `th_lua.cpp`: embeds and exposes the CorsixTH bootstrap font; this is not an original game dependency.
- `CorsixTH/Src/th_sound.cpp`: decodes entries from the sound archive passed in from Lua; no additional fixed archive filename is embedded in this C++ layer.
- `CorsixTH/Src/persist_lua.cpp`: direct file access is for save/persistence files, not game resources.
- The C++ source search for `fopen`, `ifstream`, `SDL_RWFromFile`, `IMG_Load` and `Mix_Load` found no additional fixed Theme Hospital image or audio filename. Tools and asset-build utilities do use direct file access, but those are not game runtime dependencies.

The static inventory itself is ready to guide the design of the replacement/overlay loader. Runtime tracing is a validation pass, not a reason to postpone the next architectural step.

## 12. Follow-up audit: disputed legacy resources and runtime trace

### GHOST66.DAT

The only exact-name source hit in the inspected upstream repository is `AnimView/frmMain.cpp`, where the standalone AnimView utility loads `QData/GHOST66.DAT` (alongside GHOST1 and GHOST2) into its animation-inspection UI. No exact-name game-runtime load was found.

The game-side `THLevelMap:updateShadows()` binding calls native `level_map::update_shadows()` in `Src/th_lua_map.cpp` / `Src/th_map.cpp`. That routine derives shadow flags from wall layers and neighbouring map tiles; it does not read a ghost data file. This is strong evidence that GHOST66.DAT is not required by that game shadow-calculation path. It does not prove that no other native or locally modified subsystem consumes it.

**Classification:** confirmed AnimView/tool dependency; no game-runtime dependency found in inspected upstream source; retain as unresolved until runtime and exact-local-revision checks are complete.

### P_COMP.LEX and S_COMP.LEX

Exact-name and broad `LEX` / `lexicon` searches in the inspected upstream source did not find a loader or reference. HOSP catalog metadata describes these as used for patient/staff movement, but that relationship is not represented by an identifiable call site in the inspected source tree.

**Classification:** catalog-claimed legacy resources; direct CorsixTH runtime use not established. Do not mark them definitively unused until a runtime trace of the target build and/or a format-level investigation explains the HOSP annotation.

### Runtime tracing artifact

A temporary instrumentation procedure has been added in [resource-runtime-trace.md](resource-runtime-trace.md). It instruments the Lua FileSystem methods, App resource readers, direct `io.open`, and `lfs.dir` enumeration. It records paths and operations only, not file contents. The trace is intended to be run against the exact local engine build and its configured data set.

The instrumentation is diagnostic, not a production overlay implementation. It cannot observe reads performed internally by a native decoder after Lua hands it a URI. Such cases may need OS-level tracing if the log leaves unresolved paths.

### Consequence for the replacement architecture

The runtime audit reinforces that a single wrapper around `App:readDataFile` is insufficient for a complete resource package. At minimum, the future resource-provider design must account for:
- FileSystem reads, existence/size queries, and directory enumeration;
- Bitmap and map readers that bypass the ordinary FileSystem read path;
- movie file URIs and external decoder access;
- direct custom-font/custom-graphics and user-data paths, which must be distinguished from original game resources.

No engine source files have been modified as part of this inventory update.


### Native animation format audit

A focused audit of `Src/th_lua_anims.cpp`, `Src/th_gfx.h`, and `Src/th_gfx.cpp` confirms that the CTHG loader can be used as the basis of a standalone animation set:
- `TH.anims()` creates an empty animation manager.
- `load_from_th_file()` is the legacy four-table loader and rejects non-empty animation data structures.
- `load_custom_animations()` parses CTHG blocks (`CA` named groups, `FR` frames, `SP` sprites), creates its own sprite sheet for the CTHG sprite data, and appends the resulting records.
- When called on a fresh manager, the append offsets begin at zero. The native CTHG loader itself does not require the original Theme Hospital animation tables.
- The Lua binding exposes `setCanvas()` and `loadCustom()`; canvas must be set before CTHG data is loaded.

This narrows the replacement problem: a standalone animation profile can likely use CTHG-only loading, provided all original numeric animation references in Lua are remapped or replaced with CTHG named groups. The ordinary static sprite/map sheets remain a separate issue: `TH.sheet():load()` still expects the TAB/DAT sprite table and chunk format, and the map renderer consumes a configured sheet for its tile layers.


## 13. Runtime trace: demo-level session (2026-12-08)

A first runtime trace was captured from the user's local build and demo data directory. The log starts at 15:58:43 UTC and continues through 16:07:14 UTC (about 8 minutes 31 seconds). It includes startup, main menu, loading and playing the demo level, lazy UI loads, sound archive access, and autosaves. The run is a **demo-only sample**, not a full campaign or exhaustive screen audit. Raw evidence: uploaded `corsixth-resource-trace.log` from this session.

### 13.1 Confirmed original Theme Hospital resources read

The following paths were observed through the traced runtime readers or direct file opens. They are confirmed reads in this particular session, not a claim that the list is complete for the full game.

**Core Data resources**
- `Data/VBLK-0.DAT/.TAB` — map block/tile sheet.
- `Data/VSPR-0.DAT/.TAB` — main sprite sheet.
- `Data/VSTART-1.ANI`, `VFRA-1.ANI`, `VLIST-1.ANI`, `VELE-1.ANI` — original animation tables.
- `Data/MPALETTE.DAT` — main palette.
- `Data/MPOINTER.DAT/.TAB` — cursor sheet.
- `Data/PANEL02V.DAT/.TAB` — bottom panel.
- `Data/PULLDV.DAT/.TAB` — pull-down/dialog panel. The log shows both `PullDV` and `PulldV`; these normalize to the same case-insensitive resource.
- `Data/WATCH01V.DAT/.TAB` — watch/timer.
- `Data/LANG-0.DAT` — original English string table.
- `DataM/DEMO.DAT` — read as the demo-installation marker, not a graphics asset.

**QData palettes and raw images**
- Palettes: `AREA01V.PAL`, `AWARD01V.PAL`, `AWARD02V.PAL`, `BID01V.PAL`, `BRIEF01V.PAL`, `CRED01V.PAL`, `FAME01V.PAL`, `FAX01V.PAL`, `LOAD01V.PAL`, `MAIN01M.PAL`, `PREF01V.PAL`, `SCORE01V.PAL`.
- Raw images observed: `LOAD01V.DAT`, `FACE01V.DAT`, `FAX01V.DAT`.

**QData sprite tables / fonts / placement**
- Dialog sheets observed: `FAX02V.DAT/.TAB`, `REQ04V.DAT/.TAB`, `REQ05V.DAT/.TAB`, `REQ09V.DAT/.TAB`, `REQ10V.DAT/.TAB`, `REQ11V.DAT/.TAB`.
- Font sheets observed: `FONT00V`, `FONT01V`, `FONT02V`, `FONT05V`, `FONT16V`, `FONT39V`, `FONT40V`, `FONT50V`, `FONT51V`, `FONT124V` (each observed as .DAT and .TAB).
- `QData/GHOST1.DAT` — placement ghost resource.
- `QData/SPOINTER.DAT` — startup validation read.

**Sound and movies**
- `Sound/Data/SOUND-0.DAT` — sound/speech archive read directly by the audio subsystem.
- `Sound/Midi/MIDIDEM.TXT` — MIDI track metadata read after listing the MIDI directory.
- `Anims/WINLEVEL.SMK` — startup existence/size validation and a movie URI handoff were observed. The trace proves the URI was passed to the movie subsystem; it does not prove that the native decoder consumed the entire movie.

### 13.2 CorsixTH-owned and user-owned paths seen in the same trace

These are not Theme Hospital replacement assets:
- CorsixTH Bitmap resources: `bootstrap_font.pal`, `lose.pl8`, `winlevel.pl8`, `tree_ctrl.pal/.tab/.dat`, `aux_ui.tab/.dat`, and `mainmenu720.pal/.dat`.
- CorsixTH language Lua files under `CorsixTH/Lua/languages/` were enumerated/opened to build the language set.
- The custom graphics mapping and `resources/custom-graphics/build/handyman.cthg` were opened from the user's resource checkout.
- User config, hotkeys, enabled-mod list, mod Lua files, game log and autosave files under `~/.config/CorsixTH` were accessed. These must remain outside the replaceable game-resource package.

### 13.3 Startup probes and non-read observations

- Startup validation probed `ANIMS/WINLEVEL.SMK`, `LEVELS/LEVEL.L1`, and `DATA/BUTTON01.DAT` with `fileExists` / `fileSize`. The level file was then actually read; the other two were validation/feature probes in this trace.
- `QData/SPointer.dat`, `QData/Font00V.dat`, `DataM/Demo.dat`, `Levels/Level.L1` and `Data/VBlk-0.tab` were read during install detection.
- The selected demo map `CorsixTH/Levels/demo.level` was read in addition to the original `LEVELS/LEVEL.L1` check.
- `Sound/Midi`, `Anims`, and `Intro` were enumerated. Enumeration does not mean every file in those directories was opened.
- The `WINLEVEL.SMK` URI was handed to the movie layer. Native decoder reads after URI handoff are outside this Lua trace.

### 13.4 What this run changes in the inventory

1. Confirms actual runtime use of the core VSPR/VBLK/ANI resources, MPalette, cursor, panel, pull-down, watch, selected fonts, dialog sheets, raw UI images, GHOST1, LANG-0, SOUND-0, and MIDI metadata in the demo configuration.
2. Confirms that lazy dialog and font resources are loaded during play, not all at initial startup.
3. Confirms the demo startup still depends on original install-layout checks and reads even though CorsixTH subsequently loads its own `demo.level`.
4. Confirms that the movie path is discovered and handed off, but not that a movie played.
5. Does not exercise full-game-only screens, all room/machine/staff animations, all languages/audio archives, campaign progression, awards, bank/research/policy dialogs, level transitions, or optional FFmpeg playback. Absence of those resources from this trace is not evidence that they are unnecessary.

The next trace pass should use a full-game data set and deliberately visit the remaining optional screens and gameplay situations. The current trace is sufficient to start designing the provider and migration work, but not to close the inventory.


## 14. Loader-callsite cross-check and local-build discrepancies

A second pass enumerated the literal loadRaw, loadSpriteTable, loadFontAndSpriteTable, loadGhost, loadMainCursor, and palette-loading call sites in the inspected upstream Lua tree (snapshot commit aad3bb08b2e840c3a63cb974836b0483f0103db5). This pass was used to check whether the resource families in sections 2–3 omit any active loader inputs.

### 14.1 Active raw bitmap families

The active Graphics:loadRaw call sites resolve to these original QData raw images:

- LOAD01V.DAT — loading screen.
- FACE01V.DAT — staff portrait parts (65 × 1350).
- FAX01V.DAT — fax screen.
- BANK01V.DAT, STAT01V.DAT — bank and bank-statistics screens.
- RES01V.DAT — research screen.
- TOWN01V.DAT — town map.
- AWARD01V.DAT, AWARD02V.DAT — annual report / awards.
- POL01V.DAT — hospital policy.
- GRAPH01V.DAT — graphs.
- REP01V.DAT — progress report.
- DRUGN01V.DAT — drug casebook.
- STAFF01V.DAT — staff management.

FAME01V appears only in a commented-out call in the inspected annual-report module; it is not an active loadRaw dependency in that snapshot. The raw-image call-site sweep agrees with the resource families already listed in section 2.3.

### 14.2 Active sprite-sheet families

The active game Lua call sites resolve to the following families; duplicate calls caused by savegame reload paths are not repeated here.

**Original Data sheets**
- VSPR-0 — base animation sprite sheet.
- VBLK-0 — map tile/block sheet.
- MPOINTER — primary cursor set.
- MONEY01V — floating banknotes.
- PANEL02V — bottom panel and adviser/message panels.
- PULLDV — menus and information panels (different code casing normalises to the same file).
- WATCH01V — in-game watch.

**Original QData sheets**
- Cursor: SPOINTER.
- Dialogs: REQ01V, REQ02V, REQ03V, REQ04V, REQ05V, REQ06V, REQ09V, REQ10V, REQ11V, REQ12V, REQ13V.
- Fullscreen / specialist UI: FAX02V, LETTR02V, BANK02V, DRUGN02V, GRAPH02V, REP02V, RES02V, TOWN02V, POL02V, STAFF02V, AWARD03V.
- Bitmap font sheets are the families enumerated in section 2.2; active call sites include the standard UI fonts and specialist fonts for bank, drug casebook, graphs, progress report, research, policy, town map and annual report.

**CorsixTH-owned Bitmap sheets**
- aux_ui — build-room close button, map-cell outline, debug overlays and fullscreen borders.
- tree_ctrl — directory/tree controls.

The active call-site sweep found no additional original sprite-sheet family missing from sections 2.1–2.2. It does not enumerate every sprite index used inside those sheets; numeric sprite IDs and animation IDs remain a separate migration inventory.

### 14.3 Palette and font loading implications

The active Graphics:_loadPalettes source list agrees with section 2.4: the base set always loads CorsixTH Bitmap palettes; demo/full profiles load the shared original palettes; the full profile additionally loads the bank, drug, graph, policy, report, research, staff, statistics, title and town palettes. These are eager reads even when their corresponding screen is never opened.

The runtime trace also shows the user's installed CorsixTHUnicode.ttf being opened from the CorsixTH application share directory. This is separate from the bitmap font sheets and from the compiled-in bootstrap font. Graphics:loadFontFile() selects a Unicode TTF from the configured path, compile-time path, or named font files beside the application. A standalone package that promises Unicode typography must therefore provide a redistributable TTF or declare the font as an external dependency; it must not assume the bootstrap bitmap font covers all languages.

### 14.4 Confirmed local-build Bitmap resources not explained by inspected upstream source

The 2026-12-08 runtime trace contains these additional CorsixTH-owned paths:

- Bitmap/mainmenu1080.pal
- Bitmap/mainmenu480.pal
- Bitmap/mainmenu720.pal
- Bitmap/mainmenu720.dat

They are confirmed reads by the user's local build: the trace records App:readDataFile, App:readBitmapDataFile, and the corresponding physical io.open calls. They are not original Theme Hospital assets.

However, these four names do not occur in the inspected upstream snapshot's Lua loader call sites or tracked CorsixTH/Bitmap tree. That snapshot uses dynamically enumerated mainmenu_<option>_<width>_<height>.png files for menu backgrounds. The user's local engine also uses a different filesystem-require spelling (corsixth.require) from the inspected upstream snapshot (cth_require), so the two source trees must not be treated as identical.

**Classification:** confirmed local CorsixTH Bitmap dependencies; exact loading call site and whether all four files are required remain unresolved until the local engine source is inspected. Keep these resources in the replacement checklist. Do not remove them based on the upstream PNG implementation.

### 14.5 Result and remaining boundary

The literal upstream loader-callsite sweep supports the resource-family coverage in sections 2–3 and adds an explicit Unicode TTF dependency. It also exposed the four local-build menu bitmap resources that the public upstream source audit cannot explain.

The remaining critical source-level boundary is now the exact local engine revision: its additional menu bitmap loading path, any other local-only resource loaders, and its exact native/Lua changes must be checked before declaring the inventory complete for the user's build. The next local-source check should inspect the implementation that loads mainmenu720.dat and its palette family, then compare the local graphics.lua, ui.lua, app.lua, audio.lua, map.lua, and movie_player.lua against the upstream snapshot.


### 14.6 Local Bitmap directory: file-level inventory and loader behavior

The user's local engine checkout contains `CorsixTH/Bitmap` (not a top-level `Bitmap` directory). The following files were confirmed by a local filesystem listing on 2026-12-08:

| Family | Files observed | Classification / evidence |
|---|---|---|
| Main-menu backgrounds | `mainmenu480.bmp/.dat/.pal`, `mainmenu720.bmp/.dat/.pal`, `mainmenu1080.bmp/.dat/.pal` | CorsixTH-owned indexed backgrounds. BMP files are source images; DAT/PAL are runtime format. The demo trace confirmed reads of `mainmenu720.dat` and all three palette files. |
| Auxiliary UI sheet | `aux_ui.dat/.tab/.spec` | CorsixTH-owned sprite sheet. DAT/TAB were read in the demo trace; SPEC is a build/specification input, not a runtime read established by the trace. |
| Tree-control sheet | `tree_ctrl.dat/.tab/.pal/.spec` | CorsixTH-owned tree/list UI sheet. The palette is loaded eagerly; the DAT/TAB sheet is loaded lazily by tree-control UI. SPEC is a build/specification input, not a runtime read. |
| Bootstrap font assets | `bootstrap_font.bmp/.dat/.tab/.pal` | CorsixTH-owned bootstrap-font source/build assets. The palette is read by Graphics; the native bootstrap font data is also compiled into `Src/bootstrap.cpp` by `Bitmap/mkbootstrap.lua`. The listing alone does not establish that loose DAT/TAB are runtime reads. |
| End-screen palettes | `lose.pl8`, `winlevel.pl8` | CorsixTH-owned palette files loaded by Graphics. Their corresponding screen flows still need explicit runtime exercise. |

The local source confirms these path rules:

- `App:getBitmapDir()` resolves `--bitmap-dir` or defaults to `Bitmap`, relative to the application bitmap data directory.
- `App:readBitmapDataFile(filename)` concatenates that directory and opens the file with `io.open(..., "rb")`; it optionally decompresses RNC data.
- `App:readDataFile("Bitmap", filename)` dispatches to `readBitmapDataFile`, bypassing the ordinary `FileSystem:readContents` provider.
- `Graphics:loadRaw(name, width, height, dir, ...)` defaults to 640×480, directory `QData`, and palette `name .. ".pal"`; for the `Bitmap` directory it reads `.dat` and a separately loaded palette. It truncates the data to `width * height` bytes before creating the bitmap.
- The main-menu code selects a background size and calls `loadRaw("mainmenu" .. bg_size[2], ... , "Bitmap")`. This is consistent with the local files and the runtime trace.

**Replacement implication:** Bitmap assets are part of the CorsixTH application resource set, not the Theme Hospital data set. A standalone provider must either preserve this separate application-owned resource root or explicitly virtualize the Bitmap reader as well; wrapping only `app.fs` or ordinary `readDataFile` reads will miss the direct `io.open` path. Keep build inputs (`.bmp`, `.spec`) distinct from runtime deliverables (`.dat`, `.tab`, palettes).

**Evidence boundary:** this local listing covered the named asset families above, not every file in `CorsixTH/Bitmap`. The complete directory listing and `Bitmap/readme.md` / build scripts still need review before closing the application-owned asset inventory.


#### 14.6.1 Complete local Bitmap tree (2026-12-08)

The user's complete `find CorsixTH/Bitmap -maxdepth 2 -type f` output establishes the following local tree. The README filename in this local checkout is `readme.txt`, not upstream's `readme.md`; its contents were reviewed on 2026-12-08.

**Runtime resource files**
- `aux_ui.dat`, `aux_ui.tab`: CorsixTH sprite sheet. Local `aux_ui.spec` lists 26 source sprites, including room-dialog close, map-cell outlines (base and four directions), seven debug flags, eight fullscreen borders, two machine-menu toolbar states, and three machine-dialog indicators. Runtime call sites load this sheet from map, build/edit-room, fullscreen, custom/new-game, map-editor, machine-menu, bottom-panel and resizable-dialog code.
- `tree_ctrl.dat`, `tree_ctrl.tab`, `tree_ctrl.pal`: tree-control sprite sheet and its palette. Local `tree_ctrl.spec` defines four sprites: level, leaf, collapsed, expanded. The palette is eagerly loaded; the sprite sheet is loaded lazily by tree-control UI.
- `mainmenu480/720/1080.dat` and matching `.pal`: local menu background pixel data and palettes. Corresponding BMPs are source images.
- `lose.pl8`, `winlevel.pl8`: end-screen palettes; `graphics.lua` eagerly loads them, and `movie_player.lua` explicitly requests `lose.pl8` for the lose movie path.
- `bootstrap_font.pal`: eagerly read by Graphics. The bootstrap font's DAT/TAB/PAL payload is also embedded in native `Src/bootstrap.cpp`; `mkbootstrap.lua` regenerates it from `bootstrap_font.bmp` through `mkfont.lua`. Do not assume the loose `bootstrap_font.dat/.tab` are runtime reads.

**Source images / build inputs**
- `build_room_dialog_close.bmp`
- `flag_buildable.bmp`, `flag_hospital.bmp`, `flag_passable.bmp`, `flag_travel_east.bmp`, `flag_travel_north.bmp`, `flag_travel_south.bmp`, `flag_travel_west.bmp`
- `fullscreen_border_bottom.bmp`, `fullscreen_border_bottomleft.bmp`, `fullscreen_border_bottomright.bmp`, `fullscreen_border_left.bmp`, `fullscreen_border_right.bmp`, `fullscreen_border_top.bmp`, `fullscreen_border_topleft.bmp`, `fullscreen_border_topright.bmp`
- `machine_dialog_bar.bmp`, `machine_dialog_strength.bmp`, `machine_dialog_used.bmp`
- `map_cell_outline.bmp`, `map_cell_outline_east.bmp`, `map_cell_outline_north.bmp`, `map_cell_outline_south.bmp`, `map_cell_outline_west.bmp`
- `toolbar_machinemenu_idle.bmp`, `toolbar_machinemenu_pressed.bmp`
- `tree_collapsed.bmp`, `tree_expanded.bmp`, `tree_leaf.bmp`, `tree_level.bmp`
- `mainmenu480.bmp`, `mainmenu720.bmp`, `mainmenu1080.bmp`, `bootstrap_font.bmp`

**Build/tooling files**
- `aux_ui.spec`, `tree_ctrl.spec`, `example.spec`
- `lib_bmp.lua`, `lib_spritesheet.lua`, `mkbootstrap.lua`, `mkfont.lua`, `mkraw.lua`, `mksheet.lua`
- `readme.txt` (documentation; reviewed)

**Important local/upstream divergence:** the local `aux_ui.spec` has 26 entries, whereas the inspected upstream `readme.md` described an earlier 17-sprite sheet. The local `readme.txt` also documents only those original 17 entries and is therefore stale relative to the local spec. The additional nine entries are four directional map-cell outlines, two machine-menu toolbar states and three machine-dialog indicators. Use the local spec and local call sites as authoritative for this checkout; do not copy the upstream or local README list as a complete sprite inventory. The local complete listing includes no PNG main-menu backgrounds and instead contains the three indexed DAT/PAL backgrounds observed in the runtime trace.

**Runtime classification limits:** the demo trace confirms `aux_ui` DAT/TAB and menu DAT/PAL reads. The source eagerly loads the palettes `bootstrap_font.pal`, `lose.pl8`, all three menu palettes, `winlevel.pl8`, and `tree_ctrl.pal`. The tree-control DAT/TAB sheet is lazy-loaded by its dialog; the trace should be consulted separately before asserting whether that dialog was exercised. Individual BMPs, SPEC files and Lua build tools are not runtime dependencies of the installed game when their generated outputs are present. The BMP/SPEC/tool sources are nevertheless required to reproduce or modify the application-owned artwork.

**Revised evidence boundary:** the local Bitmap file tree is complete for the reported depth; the local README and both active sprite specifications have now been reviewed. The README is stale relative to `aux_ui.spec`. Exact byte-for-byte reproduction of the generated sheets would still require auditing the local build scripts and source BMP dimensions/palettes.


### 14.7 Local campaign and level directories (2026-12-08)

The user's local listing establishes the following application-owned level data:

- `Campaigns/` contains campaign descriptors (`.campaign`), CorsixTH level configurations (`.level`), and paired map files (`.map`). The observed tree includes `ChrizmanTV.campaign`, `example.campaign`, and map/config pairs for Coffalot, Dethsdaw, Four Corners, Greyham Gardens, Holby, Hoppalong, Royal Hospital, Snuffit Sands, Tufflook, Upper Pukington, Wishinwell, and Writhe.
- `Levels/` contains standalone/custom level configurations and maps (avatar, confined_v5, example, finisham, st.peter's), the demo configuration `demo.level`, and the five original-campaign overlays `original05.level`, `original07.level`, `original08.level`, `original11.level`, and `original12.level`.
- The local listing contains no image or sprite payloads in either directory. These files are level/campaign data, not replacements for the game's graphics assets.

The Lua source path audit establishes an important distinction:

- `Map:load()` treats a numeric level argument as an original campaign level. It loads the binary map supplied through `map_file`, then loads original difficulty configuration: `EASY00.SAM` / `FULL00.SAM` / `HARD00.SAM`, followed by the corresponding per-level `EASYxx.SAM` / `FULLxx.SAM` / `HARDxx.SAM`. For levels 05, 07, 08, 11, and 12 it additionally loads the corresponding CorsixTH `Levels/originalNN.level` overlay.
- When the game detects demo data, numeric level loading instead loads CorsixTH's `Levels/demo.level` configuration.
- A non-numeric/custom level loads the map file supplied by the campaign/level configuration and then loads the corresponding CorsixTH `.level` configuration. The source documentation says named levels are looked up in `Levels` and/or `Campaigns`.
- `App` constructs a campaign directory and a user-campaign directory; user campaign data is therefore a separate source from the built-in campaign tree.

**Standalone implication:** shipping the existing `.campaign` and `.level` files alone does not remove original campaign dependencies. A standalone profile must explicitly choose a complete custom campaign/level set or provide replacements for original campaign map/configuration data. The five `originalNN.level` files are compatibility overlays for original levels, not a complete replacement campaign.

**Evidence boundary:** the local file listing confirms names and sizes, not the semantic contents of each individual campaign descriptor or level file. The loader behavior above is based on the audited Lua source; the exact local campaign-loading implementation should be checked against the user's local revision before implementation.

### 14.8 Local custom graphics directory and CTHG mapping

The user's local `CorsixTH/Graphics/` listing contains exactly:

- `file_mapping.txt`
- `handyman.cthg`

The mapping file in the resources repository branch `handyman-full-sprite-set` contains one entry: `build/handyman.cthg`. The user-visible local listing reports a compiled `handyman.cthg` of 299,804 bytes. This is the Handyman custom animation payload; it is not a replacement for the base Theme Hospital animation sheet, map block sheet, static object sprites, or the UI sheets.

The upstream `Graphics` loader reads `file_mapping.txt` only when `use_new_graphics` is enabled, then iterates the listed files and loads each CTHG file as custom animations. The ordinary animation path still loads the original `VSPR-0.DAT` and original `VSTART-1.ANI`, `VFRA-1.ANI`, `VLIST-1.ANI`, and `VELE-1.ANI` before appending the custom CTHG resources. Thus the current mapping is additive and does not establish a standalone graphics mode.

**Standalone implication:** keep the Handyman CTHG payload as one replaceable/additive animation family, but do not count it as evidence that the base character/world animation set has been replaced. The standalone graphics profile still needs a complete base animation set and migration of original numeric animation references, plus static/map/UI art.

**Evidence boundary:** the directory listing establishes the two local files and their sizes. The mapping content cited above comes from the current resources-repository branch; the user's local `file_mapping.txt` content and exact local `graphics.lua` revision should be compared before relying on byte-for-byte equivalence.


## 15. Standalone startup gate and additional entry-point dependencies

The dedicated source-level startup audit is maintained in [standalone-startup-runtime-audit.md](standalone-startup-runtime-audit.md). It documents the mandatory Theme Hospital install gate in `App:init()`, the original-install validation requirements, direct resource-access paths, and the standalone implementation order.

Additional source callsites verified in the committed engine snapshot:

- Normal UI requires `QData/Pref01V.pal` and `QData/Font00V`; minimal UI uses CorsixTH's built-in font.
- Main menu background uses CorsixTH's own `Bitmap/mainmenu*.dat` and palette resources.
- Floating money display uses original `Data/Money01V`.
- Language Lua definitions are application code, but `LoadStrings()` reads original binary string tables through `App:readDataFile()`.
- New Game difficulty options probe `Levels/Easy01.SAM` and `Levels/Hard01.SAM`; starting a new game calls the numeric original-campaign loader and assigns `TH.campaign`. A standalone profile must replace this default entry path with a custom campaign/level.
- The custom-campaign browser already scans the engine and user campaign directories and can serve as the basis for standalone campaign discovery.

These findings are additive to the inventory above and do not imply that the full runtime asset set has been exhausted.


The standalone animation implementation deliberately differs from the legacy runtime inventory: it skips VSPR-0.DAT/.TAB and the four original ANI tables, loading a CTHG-only animation manager instead. The pack's first CTHG file reserves legacy animation IDs 0–5191 with transparent placeholders; subsequent named CTHG files append new animations. This does not change the legacy Theme Hospital profile. See standalone-resource-architecture.md and standalone-startup-runtime-audit.md for the implementation details.


The map editor's built-in VBlk preset contract is broken out in [map-block-art-inventory.md](map-block-art-inventory.md): 114 active sprite indices (plus three commented-out candidates), highest active index 210. Preserve indices 0–210 in the first replacement sheet so the editor's terrain, roads, walls, door frames, hedges, foliage, ponds, and helipad presets continue to work.
