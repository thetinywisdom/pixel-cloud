# Pixel cloud

A pixel-art cloud character in four reusable forms.

There are two sizes. This folder is the **default** size (60 x 38 frames, about 29 px tall). The
**tiny** cloud, sized for small pixel towns (36 x 28 frames, 15 px tall standing, 16 at most), is in
`../tiny/`, with the same animations, names and formats.

## 1. CSS (web pages, CSS-only)

Copy `cloud.css` into your project and link it. Then:

```html
<div class="cloud cloud--idle"></div>
```

- One class picks the animation: `cloud--idle`, `cloud--walk`, `cloud--jump`, `cloud--wave`, `cloud--cheer`, `cloud--thumb`, `cloud--peace`, `cloud--point`, `cloud--shrug`, `cloud--sit`, `cloud--love`, `cloud--laugh`, `cloud--dance`, `cloud--sleep`, `cloud--surprise`, `cloud--spin`, `cloud--excited`, `cloud--sad`, `cloud--angry`, `cloud--confused`, `cloud--pickup`, `cloud--show-item`, `cloud--keep-item`, `cloud--carry-item`, `cloud--take-item`, `cloud--put-down`, `cloud--pickup-pebble`, `cloud--show-item-pebble`, `cloud--keep-item-pebble`, `cloud--carry-item-pebble`, `cloud--take-item-pebble`, `cloud--put-down-pebble`, `cloud--walk-down`, `cloud--face-down`, `cloud--walk-down-right`, `cloud--face-down-right`, `cloud--walk-right`, `cloud--face-right`, `cloud--walk-up-right`, `cloud--face-up-right`, `cloud--walk-up`, `cloud--face-up`, `cloud--walk-up-left`, `cloud--face-up-left`, `cloud--walk-left`, `cloud--face-left`, `cloud--walk-down-left`, `cloud--face-down-left`, `cloud--turn`, `cloud--carry-walk-down`, `cloud--carry-face-down`, `cloud--carry-walk-down-right`, `cloud--carry-face-down-right`, `cloud--carry-walk-right`, `cloud--carry-face-right`, `cloud--carry-walk-up-right`, `cloud--carry-face-up-right`, `cloud--carry-walk-up`, `cloud--carry-face-up`, `cloud--carry-walk-up-left`, `cloud--carry-face-up-left`, `cloud--carry-walk-left`, `cloud--carry-face-left`, `cloud--carry-walk-down-left`, `cloud--carry-face-down-left`, `cloud--carry-turn`.
- `walk-<dir>` walks and `face-<dir>` stands still facing that way. Directions: down, down-right, right, up-right, up, up-left, left, down-left.
- Size: `--cloud-px` sets one sprite pixel (default `4px`, use whole numbers). The box is 60 x 38 sprite pixels with the feet on the bottom edge.
- The storm looks (angry, confused) darken the active colorway with `color-mix()`, so they work in every color.
- Symbols (hearts, sparkles, the star, rain, lightning) use fixed colors: `--gold`, `--gold-hi`, `--red`, `--drop`. Override them on `.cloud` if you like.
- Color: add `cloud--babyblue` (default), `cloud--strawberry`, `cloud--peach`, `cloud--lemon`, `cloud--matcha`, `cloud--mint`, `cloud--lavender`, `cloud--cocoa`, or set `--t1 --t2 --t3 --k --limb` yourself.
- Pause: add `cloud--paused`.

`example.html` shows the classes. `example-game.html` adds about 30 lines of JavaScript so arrow keys or WASD walk the cloud in 8 directions.

The CSS file is large (every frame is written out as box-shadows). For a game with many sprites on screen, use the PNGs.

## 2. PNG sprite sheets (game engines)

`png/<colorway>/` has seven sheets, each at 1x (`.png`) and 4x (`@4x.png`):

| Sheet | Rows | Columns |
|---|---|---|
| `walk-8dir` | 8 directions: down, down-right, right, up-right, up, up-left, left, down-left | 4 walk frames |
| `face-8dir` | 1 | 8 standing views, turning from front through right, back and left |
| `actions` | idle, walk, jump, wave, cheer, thumb, peace, point, shrug | frames of that animation (rows are padded with empty cells) |
| `emotes` | sit, love, laugh, dance, sleep, surprise, spin | same layout |
| `expressions` | excited, sad, angry, confused | same layout |
| `pickup` | pickup, show-item, keep-item, carry-item, take-item, put-down | same layout, no item drawn in |
| `pickup-pebble` | the same four clips with the pebble drawn in | same layout |

### Picking things up (any item)

The pick-up flow: play `pickup` once (turn away, squat, grab, turn round holding the item), loop `show-item`
while the user decides, then either
- **keep it:** play `keep-item` once (onto the head), then loop `carry-item` instead of `idle`. While carrying,
  walk with `carry-walk-<dir>` and stand facing a way with `carry-face-<dir>` (sheets `carry-walk-8dir` and
  `carry-face-8dir`): the same frames as the plain walks, with the item anchor on top of the head; or
- **put it back:** play `put-down` once (turn away, squat, set it on the ground, turn back). The item is on the
  ground between the feet in the last frame; after that, draw it yourself as a thing lying there.

To put down something being carried, play `take-item` (from the head back into the hand) and then `put-down`.

These clips have no item drawn in. Each frame has an **item anchor** instead: where the item's bottom-center
sits, and whether the item is in front of or behind the cloud (or hidden, while the cloud holds it in front
of its body with its back turned). Draw any item image at that point and it will lie on the ground, ride in
the mitten and sit on the head.

- Anchors are in `png/sheets.json` (1x pixels) and `app/animations.json` (pixels of the app files).
- Placing an item: left edge = `floor(x - width / 2)`, bottom edge = `y`, both in sprite pixels. In the
  app files multiply by 8; snapping the left edge to a multiple of 8 px keeps pixel-art items
  on the cloud's pixel grid.
- Sample items are in `png/items/` and `app/items/`: pebble, star, apple, coin, flower. Items up to about 8 sprite pixels
  wide (4 for the tiny size) look right; wider ones get covered by the legs while on the ground.
- In CSS, add the item as a child: `<div class="cloud cloud--pickup"><i class="cloud__item cloud__item--pebble"></i></div>`,
  or put your own `<img>` inside `<i class="cloud__item">`.
- Ready-made example with the pebble drawn in: the pick-up clips with `-pebble` added to their names
  (`pickup-pebble`, `show-item-pebble`, `put-down-pebble` ...; sheet `pickup-pebble`). To bake other items the same way, add
  them to `BAKE_ITEMS` in `tools/export.py`; to draw a new item, add it to `PROPS` in `tools/anim.py`.

## 3. App assets (iOS and Android apps, any framework)

`app/<colorway>/` has one file per animation with a transparent background, already scaled up 8x
(480 x 304 pixels) so it stays sharp without any special image settings:

| Folder | Format | Use it when |
|---|---|---|
| `apng/` | Animated PNG | First choice on iOS and in Flutter. Full quality. |
| `webp/` | Animated WebP (lossless) | First choice on Android and in React Native (expo-image). Smallest files. |
| `gif/` | GIF | Fallback that works everywhere. |
| `still/` | PNG | First frame of every animation, plus the 8 standing views (`face-<dir>`). |

`app/animations.json` lists each animation's frame count, per-frame timing, total length and whether it is meant
to play once (`playOnce`) or loop. The files themselves loop forever; to play one once, show it for `totalMs`
and then switch back to `idle`.

Display them at 1/3 of their pixel size or smaller on a phone (160 x 101 points) and they will be pixel-sharp
on every screen. To change the scale, edit `APP_SCALE` in `tools/export.py`.

## 4. Source (regenerate after changes)

`tools/` holds the Python that draws everything. Python 3 and Pillow are needed:

```bash
pip install pillow
cd source
python3 anim.py      # rebuilds the preview page
python3 export.py    # rebuilds dist/ (CSS, PNGs, JSON)
```

- Body shape: `P3` in `anim.py` (3D puffs).
- Hands and gestures: `OPEN`, `FIST`, `THUMB`, `PEACE`, `POINT` in `anim.py`.
- Animations: `ANIMS`, `EMOTES`, `EXPRESSIONS` and `walk_pose()` in `anim.py`.
- Mouth shapes: `MOUTHS`. Emote symbols and the pickup star: `FX`.
- Colorways: `MM` in `build.py`.
