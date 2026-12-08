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
- `QData/GHOST66.DAT`: the HOSP directory catalogue marks this as used for in-game shadow casting. The current source search did not reveal a direct Lua call site, so retain it as a probable runtime dependency pending a trace of shadow rendering/native animation code.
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
