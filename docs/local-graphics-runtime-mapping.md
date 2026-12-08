# Local graphics mapping audit (2026-12-08)

Repository: `catneye/CorsixTH-gpt-res`, branch `handyman-full-sprite-set`.

## Confirmed local configuration

The user's local CorsixTH configuration reports:

- `use_new_graphics = true`
- `new_graphics_folder = /home/plintus/NetBeansProjects/CorsixTH-gpt-res/resources/custom-graphics`

The configured folder is the resources repository's `resources/custom-graphics` directory. It is a distinct physical directory from the engine checkout's `CorsixTH/Graphics`; neither path is a symlink to the other.

## Two different mappings

The engine checkout's `CorsixTH/Graphics/file_mapping.txt` lists:

- `plant_anim.dat`
- `handyman.cthg`

The resources checkout's configured `resources/custom-graphics/file_mapping.txt` lists:

- `build/handyman.cthg`

The user's filesystem search found:

- `CorsixTH/Graphics/handyman.cthg`: 299,804 bytes
- `resources/custom-graphics/build/handyman.cthg`: 570,119 bytes
- no `plant_anim.dat` in the two searched graphics trees.

Because `new_graphics_folder` points to the resources checkout, the resources mapping is the active mapping when the local engine honors this configuration. The engine checkout's `CorsixTH/Graphics/file_mapping.txt` is not the mapping selected by that configured path. The local CTHG under `CorsixTH/Graphics` is therefore a separate, older/different copy, not the file named by the active mapping.

## Runtime and standalone implications

The active mapping loads the combined `build/handyman.cthg` payload. This confirms only the configured custom animation addition. It does not replace the original base `VSPR-0.DAT/.TAB` sheet or the four original animation tables. The current graphics path remains additive: original animation resources are loaded before custom CTHG entries.

The Handyman CTHG file is not a replacement for the map block sheet, static object art, UI sheets, palettes, fonts, or other original graphics families.

## Evidence boundary

The configuration, directory paths, mapping contents, file sizes, and absence of `plant_anim.dat` in the searched paths were supplied by the user's local command output. The conclusion about which mapping is active follows from the configured `new_graphics_folder` and the audited loader behavior. This audit does not establish whether the unconfigured engine-local mapping is used by another launch configuration or command-line override; nor does it prove every possible graphics resource path has been enumerated.
