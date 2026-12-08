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

## Replacement constraints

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
