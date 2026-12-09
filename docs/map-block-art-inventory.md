# VBlk map-block art inventory

Source: CorsixTH-src/CorsixTH/Lua/dialogs/resizables/map_editor.lua, standalone branch snapshot.

The map editor source contains 211 numeric matches when commented-out entries are included. There are 114 unique active sprite indices (117 unique values including three commented-out candidates). The highest active referenced index is 210, so a replacement VBlk-0 sheet must contain at least 211 entries to preserve the built-in editor presets.

## Built-in map-editor categories

| Category | Sprite indices | Art represented |
|---|---|---|
| Outside ground and path transitions | 1–15, 61–64, 205–208 | Grass variants, concrete/path variants, grass-to-concrete edge/corner transitions, rocks, garden marble in intact/cracked/broken states |
| Interior floors | 16–23, 66, 70, 76 | Carpet, checkerboard, red/blue floor variants, wooden floor, light-centre/corner variants |
| Roads | 41–45, 47–53, 55–58 | Road markings, double yellow lines, white discontinuous centre line, red braking/edge markings, grey road edges |
| Ponds | 59, 60, 65, 68, 69, 71–73, 77–80 | Four pond edges, four corners, water, water lilies, two water-plant variants |
| North wall and doorway | 114, 116, 118, 120, 122, 124, 126, 157, 159, 161, 163 | Exterior/interior wall segments, window opening segments, two-part exterior and interior door frames |
| West wall and doorway | 115, 117, 119, 123, 125, 127, 158, 160, 162, 164 | Exterior/interior wall segments, window opening segments, two-part exterior and interior door frames |
| Hedges | 176–191 | Straight, corner, three-way and four-way hedge joins; shrub and hole variants |
| Foliage | 192–204 | Shrubs, bushes, ground plants, dead tree, low plants and flowerbeds |
| Lamp posts | 209–210 | North/south lamp-post orientations |

The helipad preset reuses road sprites 4 and 5 in a 5×5 arrangement; it does not introduce additional VBlk IDs.

## Wall and doorway geometry confirmed from source

The renderer draws each wall sprite at `tile_x - 32, tile_y - sprite_height + 32`. The floor tile is a 64×32 isometric diamond. Its north edge projects from `(32,0)` to `(64,16)`; its west edge projects from `(0,16)` to `(32,0)`. A wall is the vertical extrusion of one of these sloped edges, so its face must be a parallelogram on the full 64px-wide sprite canvas—not a rectangular half-canvas. Because the renderer aligns the sprite bottom with `tile_y + 32`, the wall's base must occupy output rows 64–80, leaving the final 16px transparent; this makes the base coincide with the north/west edge rather than the diamond's south point. Horizontal wall-course details must be clipped to the same parallelogram.

The map-editor doorway presets place two complete wall segments with one tile of space between them, then create the entrance door object in that middle tile:
- North: wall sprites at `(1,1)` and `(3,1)`, door at `(2,1)`.
- West: wall sprites at `(1,3)` and `(1,1)`, door at `(1,2)`.

The words “left part” and “right part” in doorway sprite descriptions identify which side of the entrance the wall segment occupies. They do not mean that half of each sprite is transparent. The placeholder generator now draws north and west wall faces as their corresponding isometric parallelograms. This is structural placeholder art, not finished wall design.

## Standalone door animation placeholders

The standalone legacy animation index now contains visible, one-frame door art
for the animation IDs referenced by the built-in Lua object definitions:
- Standard door: 104 (north), 106 (west).
- Entrance door right/master leaf: 308 (north), 312 (west).
- Entrance door left/slave leaf: 316 (north), 318 (west).

All other legacy animation IDs remain transparent placeholders. The door
art is intentionally schematic; it exists to make entrances visible and
test object placement before final door artwork and opening animations exist.

## Replacement constraints

0. Every ordinary map tile must occupy a 64×32-pixel isometric footprint. CorsixTH projects one map step by 32×16 pixels in each axis, so a tile diamond spans 64×32 pixels. Multi-height wall and foliage sprites scale from that base footprint.
1. Preserve the existing semantic assignments for indices 0–210 initially. The editor's presets refer to these numeric IDs directly.
2. Keep the four map layers and their draw-flag semantics unchanged in the first pass.
3. Build the new VBlk DAT/TAB with complex encoding in standalone mode.
4. If the tile taxonomy changes later, update the map editor presets, any shipped map data, and the art manifest together.
5. The map editor's current preset list is not proof that all VBlk indices 0–210 are used by runtime maps. It is the known minimum contract from this editor source.

## Art-production order

1. Grass base tiles and grass/concrete transitions.
2. Interior floor tiles.
3. Road tiles and markings.
4. North/west walls and windows.
5. Doorway frame segments.
6. Pond/water tiles.
7. Hedges and foliage.
8. Lamp posts and garden marble variants.


A machine-readable index with one row per active sprite ID, category, height, layer type, multi-tile offsets, and source comment is available in [map-block-sprite-index.csv](map-block-sprite-index.csv).


A first placeholder implementation is generated by resources/build-standalone-vblk.py. It reads map-block-sprite-index.csv, creates 211 indexed BMP entries (including dummy slots), writes the VBlk-0 complex DAT/TAB pair, and creates the initial shared MPalette/QData palettes. The art is intentionally schematic and will be refined later.
