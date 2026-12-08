# Standalone resource manifest — replacement work plan

Status: initial manifest derived from the source audit. This is a work plan, not a claim that replacement assets already exist.

Target: a CorsixTH distribution that starts and runs without a Theme Hospital installation or Theme Hospital resource files. The legacy Theme Hospital profile must continue to work.

## Manifest principles

1. Every runtime resource must have an explicit owner, path, format, loader, and replacement status.
2. Keep CorsixTH application resources separate from game-content resources.
3. Preserve existing legacy numeric IDs where possible during the first graphics replacement pass. Where IDs cannot be preserved, generate and maintain an explicit migration map.
4. A resource family is not complete merely because its files exist: every consumer and every runtime path must be redirected and tested.
5. The standalone package must not require original TH assets as hidden fallbacks.

## A. Engine-owned bootstrap/application assets

| Resource family | Current files / path | Current consumer | Standalone target | Status |
|---|---|---|---|---|
| Built-in bootstrap font | Compiled into native CorsixTH | Graphics:loadBuiltinFont(); minimal UI | Keep as bootstrap font initially; later optional own font | Engine-owned; no TH dependency |
| CorsixTH Bitmap UI | CorsixTH/Bitmap/aux_ui.*, tree_ctrl.*, mainmenu*.dat/.pal, lose.pl8, winlevel.pl8 | UI, dialogs, menu, movie overlays | Keep as engine UI assets initially; redesign independently if desired | Existing CorsixTH assets |
| Unicode TTF | Config/compile path or font beside app | Graphics:loadFontFile() | Bundle an appropriately licensed font or use built-in font | External optional dependency |

These are not Theme Hospital resources. They should not be confused with the game-content replacement set.

## B. Game graphics

| Resource family | Legacy source path / format | Runtime consumer | Standalone replacement requirement | Status |
|---|---|---|---|---|
| Main animation sprite sheet | Data/VSPR-0.DAT/.TAB | Graphics:loadAnimations() | New sprite sheet or CTHG-only animation pack; preserve or migrate all numeric IDs | Not replaced |
| Animation tables | Data/VSTART-1.ANI, VFRA-1.ANI, VLIST-1.ANI, VELE-1.ANI | Graphics:loadAnimations() | Generate compatible tables or use a standalone animation manifest/CTHG loader | Not replaced |
| Main map block sheet | Data/VBLK-0.DAT/.TAB | App:_loadLevel() -> Map:setBlocks() | New ground, grass, path, wall, window, door, and map-layer art; preserve or migrate block IDs | Not replaced |
| Main palette | Data/MPalette.dat | Graphics:_loadPalettes(), default sprite-table palette | New palette coordinated with all indexed sheets | Not replaced |
| Money sheet | Data/Money01V.DAT/.TAB | World:newFloatingDollarSign() | New banknote/digit sprites or remove/replace numeric sprite-list path | Not replaced |
| Cursor sheets | Data/MPointer.DAT/.TAB, QData/SPointer.DAT/.TAB and cursor palettes | Graphics:loadMainCursor() | New pointer art and cursor palette mapping | Not replaced |
| Bottom panel | Data/Panel02V.DAT/.TAB | Game UI / bottom panel | New in-game panel sheet | Not replaced |
| Pull-down panels | Data/PullDV.DAT/.TAB | Menus and information panels | New menu/dialog sheet | Not replaced |
| Watch | Data/Watch01V.DAT/.TAB | In-game clock/watch | New watch/timer art | Not replaced |
| QData interface sheets | Fax02V, Req04V, Req05V, Req09V, Req10V, Req11V and other lazy sheets listed in resource-inventory.md | Dialogs, request/fax UI, screen panels | New sheet art and matching palettes | Not replaced |
| QData raw screens | Face01V, Fax01V, Load01V and other raw images listed in inventory | UI screens and portraits | New images and palettes | Not replaced |
| QData fonts | Font00V, Font01V, Font02V, etc. | Text, dialogs, labels, numeric displays | New font sheets or TTF-backed replacement with compatible metrics | Not replaced |
| Ghost/shadow data | QData/GHOST1.DAT and any proven runtime ghost tables | Palette ghosting / sprite effects | New ghost data or code-generated replacement; validate all consumers | Audit incomplete |
| Handyman custom animation | resources/custom-graphics/build/handyman.cthg | CTHG append path | Incorporate into the complete standalone animation set | Partial replacement only |

### Numeric ID contract

Lua definitions contain many numeric animation IDs for patients, staff, doors, death, moods, machines, furniture, and build previews. Static sprite sheets and map tile layers also use numeric indices. The replacement pipeline must either preserve the old ID contract with compatible generated tables/sheets or migrate every dependent definition and map in a controlled way.

The current Handyman CTHG file adds animation records after the legacy animation set; it does not replace the base animation system.

## C. Maps and campaigns

| Resource family | Current path / format | Consumer | Standalone requirement | Status |
|---|---|---|---|---|
| Original map data | Levels/Level.L1 ... Level.L12 | Map:getRawData() | Replace with newly authored map data | Not replaced |
| Difficulty data | Levels/EASY*.SAM, FULL*.SAM, HARD*.SAM | Map:_loadOriginalCampaignLevel() | Replace with custom difficulty/level definitions or remove original campaign path | Not replaced |
| CorsixTH map overlays | Levels/original05.level, original07.level, original08.level, original11.level, original12.level | Original campaign map loader | Re-author only if preserving equivalent maps; not a full campaign replacement | Compatibility data |
| Custom campaign files | Campaigns/*.campaign, *.level, *.map | Campaign/level browser and loader | Ship a complete original standalone campaign with custom maps | Existing format supported; no default campaign selected yet |
| User campaigns/levels | User-configured directories | Campaign/level browsers | Keep user data separate from shipped resources | User data |

The New Game action currently starts numeric original level 1 and assigns TH.campaign. Standalone mode must choose a custom default campaign/level and bypass original SAM probes.

## D. Text and language

| Resource family | Current path / format | Consumer | Standalone requirement | Status |
|---|---|---|---|---|
| Language Lua definitions | CorsixTH/Lua/languages/*.lua | Strings:init() | Keep as engine language definitions or author new ones | Application-owned |
| Original binary strings | Data/LANG-0.DAT etc. | Strings:LoadStrings() via App:readDataFile() | Replace with independently authored string tables or a new format | Not replaced |
| Charset detection | CRC of QData/Font00V.dat | App:checkInstallFolder() | Remove TH-font CRC dependency; define charset in standalone manifest/config | Not replaced |

## E. Audio and video

| Resource family | Current path / format | Consumer | Standalone requirement | Status |
|---|---|---|---|---|
| Speech and SFX archives | Sound/Data/Sound-*.dat | Audio:initSpeech() -> native sound archive decoder | New archive content or a new standalone audio format/loader | Not replaced |
| Background music | Sound/Midi/*, optional waveform files and MIDI.TXT | Audio:init() | Ship original standalone music or support an external/user music folder without TH dependency | Not replaced |
| SoundFont | External .sf2/.sf3 lookup | SDL MIDI backend | Bundle licensed SoundFont or make waveform music the default | Optional external dependency |
| Movies | Anims/*.SMK, Intro/*.SM4 | MoviePlayer:init() and native decoder | New video content or remove/replace legacy movie paths | Not replaced |

## F. Startup and distribution

| Resource family | Current path / behavior | Standalone requirement | Status |
|---|---|---|---|
| Install validation | App:checkInstallFolder() requires TH files and Font00V CRC | Add a separate standalone manifest validation path | Blocking |
| Resource root | FileSystem:setRoot() physical directory or ISO | Use standalone package root with defined directory layout; preserve legacy root behavior | Design pending |
| New graphics mapping | new_graphics_folder/file_mapping.txt | Keep as optional authoring/override mechanism, not the primary standalone manifest | Additive only |
| Save/config/log data | User-configured paths | Keep outside shipped game resources | Existing user data |

## Completion criteria

A standalone profile is complete only when all of the following pass without a Theme Hospital data directory:

1. Startup and base menu.
2. Language and all required string tables.
3. New Game enters the standalone default campaign.
4. Map loads with the replacement block sheet.
5. All staff, patients, machines, furniture, doors, effects, and UI animations resolve.
6. All UI sheets, palettes, cursors, fonts, and dialogs resolve.
7. Save, load, restart, and campaign progression work.
8. Sound effects, speech, music, and any shipped movies work or are deliberately disabled/replaced.
9. Resource tracing shows no attempts to read original Theme Hospital paths.
10. The legacy Theme Hospital profile still starts and behaves as before.


## Standalone pack manifest format (engine support added)

The resource root is selected with the config setting standalone_resources. The root must contain a UTF-8 text file named corsixth-standalone.txt with these required keys:

    format_version=1
    charset=cp437
    default_campaign=Campaigns/default.campaign

- format_version must be 1.
- charset must be cp437 or mik. It replaces the legacy Font00V CRC-based charset detection.
- default_campaign is a relative path from the resource root. Use forward slashes in the manifest. Parent-directory traversal and absolute paths are rejected.
- The referenced campaign file must exist.

The standalone loader checks a boot-critical resource set before continuing: main palette, map and animation sheets/tables, pointer and UI sheets, money/watch sheets, Lang-0, startup fonts, loading screen bitmap, and the complete eager QData palette set. A missing file is reported as an incomplete resource pack rather than being discovered later as an opaque graphics-loader failure.

The pack may include a Graphics/file_mapping.txt and CTHG files. In standalone mode the engine reads this mapping from the pack's own Graphics directory regardless of the user's legacy use_new_graphics setting. The existing external custom-graphics folder remains the legacy-mode behavior.

The New Game action loads default_campaign through the existing custom-campaign loader. The campaign and level browsers also include the standalone pack's Campaigns and Levels directories.

### Current implementation boundary

The engine-side standalone profile plumbing is now committed in the resource repository:

- config_finder.lua: standalone_resources setting;
- app.lua: standalone manifest/root validation and pack-owned campaign/level/graphics paths;
- graphics.lua: standalone pack's custom animation mapping;
- dialogs/resizables/new_game.lua: New Game routes to the manifest's default campaign;
- custom_campaign.lua and custom_game.lua: standalone pack campaign/level discovery.

This is startup and content-root plumbing only. It does not create replacement assets. The pack still needs the required files in the manifest's expected legacy-compatible formats, a complete custom campaign/map, and replacements for all remaining original graphics/string/audio resources. No local game launch has been requested or performed yet; the first launch test is a deliberate critical checkpoint after a minimally complete pack is assembled.


The boot-critical validation list currently includes:
- Data: MPalette; VBlk-0; VSpr-0; VStart-1, VFra-1, VList-1, VEle-1; MPointer; Panel02V; PullDV; Watch01V; Money01V; Lang-0.
- QData: SPointer; Font00V, Font01V, Font39V, Font40V; Load01V raw bitmap; all eagerly loaded demo/full palettes (Area, Award01/02, Bid, Brief, Cred, Fame, Fax, Load, Main, Pref, Score, Bank, DrugN, Graph, Pol, Rep, Res, Staff, Stat, Title, Town).

This is a startup/core-playability gate, not the complete lazy-resource list. Additional QData sheets, fonts, and raw images remain required for the corresponding dialogs/screens and are catalogued in resource-inventory.md.

Recommended pack layout:

    <resource-root>/
      corsixth-standalone.txt
      Data/
      QData/
      Levels/
      Campaigns/
      Sound/
      Anims/       (optional)
      Intro/       (optional)
      Graphics/
        file_mapping.txt
        build/
          *.cthg

The Graphics mapping is loaded from this pack-owned directory in standalone mode. CTHG files listed there are still appended after the pack's VSPR/ANI animation set; they do not replace it.


## Standalone sprite-sheet encoding

The bundled sheet encoder in CorsixTH/Bitmap/lib_spritesheet.lua implements complex encoding; its simple encoder is still marked TODO. The mksheet.lua specification requires complex=true and rnc=false. The mkfont.lua pipeline also emits complex sheets.

The standalone profile now forces complex=true in Graphics:loadSpriteTable(), including the map block sheet and sheets whose legacy callsites pass false. Legacy Theme Hospital mode retains the original per-call complex argument.

Therefore all standalone DAT/TAB sprite sheets must be generated with complex encoding. This includes VBlk-0, VSpr-0, UI sheets, cursors, money/watch sheets, and bitmap-font sheets. Raw indexed images such as Load01V use the separate mkraw.lua path and their own .pal files.
