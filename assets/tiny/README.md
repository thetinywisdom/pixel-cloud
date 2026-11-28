# Marshmallow cloud: tiny

The town-sized cloud: **15 px tall standing, 16 px at most** (breathing in), about 18 px wide, for pixel
worlds where a person is around 5 x 15 px. Every animation of the normal cloud is here, drawn natively at
this size (not shrunk), with the same names, timings and item anchors.

- **Frames are 36 x 28 px.** The feet are on the bottom row and the body is centred on column 18, so
  anchor each frame at (18, 28): its bottom-centre. The extra room above is for jumps, raised hands and
  the little symbols (hearts, Zs, the question mark).
- Everything works like the normal kit (see `../normal/README.md`): `cloud.css`, `png/<colorway>/` sheets with
  `png/sheets.json`, `app/<colorway>/` animated files with `app/animations.json`, and the items.
- Items are tiny too (`png/items/`): pebble, star, apple, coin, flower, 2 to 3 px wide. Draw any item at the item anchors.
- To change it: the tiny drawing rules (sizes, mittens, gestures, mouths, symbols, items) are in
  `tools/tinyanim.py`; the animations themselves come from `tools/anim.py`, shared with the normal cloud.
  Rebuild with `python3 export.py && python3 export.py tiny`.
