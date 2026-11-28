# Pixel cloud

A pixel-art cloud character with a mouth and no eyes, in two sizes:

| Size | Frame | Standing height | For |
|---|---|---|---|
| `default` | 60 × 38 px | about 29 px | apps, mascots, bigger pixel art |
| `tiny` | 36 × 28 px | 15 px (16 at most) | small pixel towns, where a person is about 5 × 15 px |

Both sizes have the same 60 animations: idle, an 8-direction walk and standing views, a full turnaround,
gestures (wave, cheer, thumbs up, peace, point, shrug, jump), emotes (sit, love, laugh, dance, sleep,
surprised, spin), expressions (excited, sad with rain, angry thunderstorm, confused darkening) and picking
up any item (pick up, show, then keep it on its head or put it back down; it walks with it on its head). 8 colorways, baby blue by default, or any colours you like.

There are three ways to use it, from easiest to most hands-on:

1. **An HTML tag**: `<pixel-cloud anim="wave">`, for web pages.
2. **A JavaScript library**: draw it on any `<canvas>` in your game loop. No dependencies, no image files to
   host: the frames are inside the library (about 70 KB for both sizes).
3. **Art files** in `assets/`: PNG sprite sheets with timing JSON for game engines (Unity, Godot, Phaser,
   GameMaker...), animated PNG/WebP/GIF for apps, and a CSS-only version.

## Add it to a project

From GitHub, with npm (any project with a bundler: Vite, webpack, Next.js...):

```bash
npm install github:thetinywisdom/pixel-cloud
```

```js
import { createCloud } from 'pixel-cloud';
import 'pixel-cloud/element';          // for the <pixel-cloud> tag
```

In a plain HTML page, straight from a CDN (works while the repository is public):

```html
<script type="module" src="https://cdn.jsdelivr.net/gh/thetinywisdom/pixel-cloud@main/src/element.js"></script>
<script type="module">
  import { createCloud } from 'https://cdn.jsdelivr.net/gh/thetinywisdom/pixel-cloud@main/src/cloud.js';
</script>
```

`@main` follows the latest version (the CDN refreshes it within about 12 hours). To pin a page to one
version, make a release on GitHub (for example tag `v1.0.0`) and use `@v1.0.0` instead; with npm, use
`npm install github:thetinywisdom/pixel-cloud#v1.0.0`.

Or copy the folder into your project and import `src/cloud.js` by path. Pages must be served over
http(s), not opened as `file://`, because browsers only load ES modules over http.

## 1. The HTML tag

```html
<script type="module" src="pixel-cloud/src/element.js"></script>

<pixel-cloud anim="wave"></pixel-cloud>
<pixel-cloud size="tiny" anim="love" color="peach" scale="6"></pixel-cloud>
<pixel-cloud anim="pickup" item="apple" once></pixel-cloud>
```

Attributes, all optional and all live (change them from script and the cloud follows):

| Attribute | Values |
|---|---|
| `size` | `default` (if left out) or `tiny` |
| `anim` | any animation name, see below (default: idle) |
| `color` | a colorway: `babyblue`, `strawberry`, `peach`, `lemon`, `matcha`, `mint`, `lavender`, `cocoa` |
| `scale` | whole-number enlargement (2 unless set, 4 for tiny) |
| `dir` | face a direction when there is no `anim` |
| `item` | the item for the pick-up animations: `pebble`, `star`, `apple`, `coin`, `flower` |
| `once` | play the animation once, then stand |
| `paused` | freeze it |

The tag's `.cloud` property is the library object below, for anything more.

## 2. The library

```js
import { createCloud } from 'pixel-cloud';      // or './pixel-cloud/src/cloud.js'

const cloud = createCloud({ size: 'tiny', color: 'babyblue' });

function frame() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  cloud.move(dx, dy);                 // walks 8 ways while (dx, dy) is not zero, stands when it is
  cloud.draw(ctx, x, y);              // feet at (x, y)
  requestAnimationFrame(frame);
}
```

Use a canvas with `image-rendering: pixelated` and draw at whole-number scales so the pixels stay crisp.

| Call | What it does |
|---|---|
| `createCloud({ size, color, item, anim, now })` | Makes a cloud. `size`: `'default'` (if left out) or `'tiny'`. `color`: a colorway name or `{ light, mid, shade, mouth, limbs }`. `item`: a built-in item name or any image or canvas. `now`: your game's clock in ms, if you have one. |
| `cloud.draw(ctx, x, y, { scale })` | Draws the current frame with the feet at (x, y) (bottom row on y − 1, centred on x). |
| `cloud.play(name, { once, then })` | Plays an animation. Jumps, gestures and the pick-up play once by default and then stand; the rest loop. `then`: the animation to play afterwards, or a function. |
| `cloud.move(dx, dy)` | Walks in the direction of (dx, dy), or stands facing the last direction when both are 0. Does not interrupt a play-once animation. |
| `cloud.face(dir)` | Stands facing a direction (the front view breathes). |
| `cloud.busy` | True while a play-once animation runs. |
| `cloud.setColor()`, `setItem()`, `setSize()` | Change them at any time. |
| `cloud.anchor()` | Where the carried item sits in the current frame, for drawing your own. |
| `cloud.frame()` | The current frame as a canvas (to upload as a texture in a WebGL engine). |
| `drawItem(ctx, name, x, y, { size, scale })` | Draws a built-in item on its own, e.g. lying on the ground. |
| `animationNames(size, group)` | The animation names; groups: `basic`, `emote`, `expression`, `pickup`, `walk`, `face`, `carry-walk`, `carry-face`, `turn`. |
| `cloud.carrying`, `cloud.setCarrying(on)` | Whether it has the item on its head (set by `keep-item`, cleared by `take-item`). |
| `directionFor(dx, dy)`, `COLORWAYS`, `DIRECTIONS`, `ITEMS` | Helpers and lists. |

Types are in `src/cloud.d.ts`.

### Picking something up

```js
cloud.setItem('pebble');                // or any image: cloud.setItem(myImage)
cloud.play('pickup');                   // turns away, squats, grabs, turns back, then holds it up (show-item)

// the user keeps it:
cloud.play('keep-item');                // puts it on its head; from now on cloud.carrying is true and
                                        // move() walks and stands with the item riding on its head

// or the user does not keep it:
cloud.play('put-down', { then: () => { /* the item now lies at the cloud's feet: draw it there */ } });

// putting down something it carries: take it off its head first
cloud.play('take-item', { then: () => cloud.play('put-down') });
```

While it shows an item (`show-item`), `move()` waits for one of the two choices.

The animations hold no item, only where it goes in each frame (on the ground between the feet, in the
mitten, on the head), so any item works. Items up to about 4 px wide suit the tiny size, up to about 8 px the
default size.

### In the tiny-characters town

The town draws any sprite that has its own `draw`, so making the player a cloud is one line:

```js
const cloud = createCloud({ size: 'tiny' });
you.draw = (g, s) => cloud.draw(g, s.x, s.y);
// each frame, from how far `you` moved: cloud.move(dx, dy)
```

### Animation names

- Basics: `idle`, `walk` (in place), `jump`, `wave`, `cheer`, `thumb`, `peace`, `point`, `shrug`
- Emotes: `sit`, `love`, `laugh`, `dance`, `sleep`, `surprise`, `spin`
- Expressions: `excited`, `sad`, `angry`, `confused`
- Pick-up: `pickup`, `show-item`, `keep-item`, `carry-item`, `take-item`, `put-down`
- Carrying: `carry-walk-<dir>` and `carry-face-<dir>` (picked for you by `move()` and `face()` while carrying),
  `carry-turn`
- Moving: `walk-<dir>` and `face-<dir>` for `down`, `down-right`, `right`, `up-right`, `up`, `up-left`,
  `left`, `down-left`; `turn` spins through all 8 views

## 3. Art files for engines and apps

`assets/default/` and `assets/tiny/` each have:

- `png/<colorway>/*.png`: sprite sheets, one animation per row, at 1x and 4x, with `png/sheets.json` (frame
  size, frame counts, per-frame durations in ms, item anchors). Slice into frame-size cells, anchor each at
  its bottom centre, and turn texture smoothing off.
- `app/<colorway>/`: one file per animation as animated PNG, WebP and GIF, pre-scaled 8x, with
  `app/animations.json`. For iOS and Android apps (show them in an image view).
- `cloud.css`: a CSS-only version (`<div class="cloud cloud--wave">`), with `example.html`.
- `png/items/`, `app/items/`: the built-in items.

Their READMEs have the details.

## Examples

Serve the package folder (`python3 -m http.server`) and open:

- `examples/index.html`: every animation of both sizes, with colour and item pickers
- `examples/game.html`: walk around with the arrow keys, pick things up (Space), keep them on its head (K)
  and walk with them, put them back down (X), emote (E), switch size (T)

## Changing the character

Everything is generated by the Python in `tools/` (needs Python 3 and Pillow). The animations are defined
once in `tools/anim.py` and drawn at both sizes; the tiny size's own drawing rules (mittens, mouths,
symbols, items) are in `tools/tinyanim.py`.

```bash
pip install pillow
python3 tools/build_all.py     # rebuilds src/data/ and assets/ (about 2 minutes)
npm test                       # checks the library draws every frame exactly as the art files
```

The tests use Playwright with Chromium (`npm install playwright` if your machine does not have it).
