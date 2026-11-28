// Pixel cloud: a pixel-art cloud character, in two sizes, for any canvas.
//
//   import { createCloud } from './src/cloud.js';
//   const cloud = createCloud({ size: 'tiny', color: 'babyblue' });
//   cloud.play('wave');
//   function frame() { ctx.clearRect(0, 0, w, h); cloud.draw(ctx, x, y); requestAnimationFrame(frame); }
//
// draw(ctx, x, y) puts the cloud's feet at (x, y): its bottom row lands on y - 1, centred on x,
// the same convention as the tiny-characters town. No dependencies; the frames are inside this package.
//
// Exports: createCloud, drawItem, SIZES, COLORWAYS, DIRECTIONS, ITEMS, animationNames, directionFor, paletteFor

import defaultSize from './data/default.js';
import tiny from './data/tiny.js';
import PALETTE from './data/palette.js';

export const SIZES = { default: defaultSize, tiny };
export const COLORWAYS = Object.keys(PALETTE.colorways);
export const DIRECTIONS = ['down', 'down-right', 'right', 'up-right', 'up', 'up-left', 'left', 'down-left'];
export const ITEMS = Object.keys(defaultSize.items);

/** Every animation name for a size, optionally only one group:
 *  'basic', 'emote', 'expression', 'pickup', 'walk', 'face', 'carry-walk', 'carry-face', 'turn'. */
export function animationNames(size = 'default', group) {
  const d = dataFor(size);
  return Object.keys(d.anims).filter((n) => !group || d.anims[n].group === group);
}

/** The 8-way direction for a movement vector (screen coordinates, y down). */
export function directionFor(dx, dy, fallback = 'down') {
  if (!dx && !dy) return fallback;
  const deg = (Math.atan2(dx, dy) * 180) / Math.PI;          // 0 = down, 90 = right
  return DIRECTIONS[((Math.round(deg / 45) % 8) + 8) % 8];
}

function dataFor(size) {
  const d = SIZES[size];
  if (!d) throw new Error(`pixel-cloud: unknown size "${size}" (use "default" or "tiny")`);
  return d;
}

// ── colours ──
const hex = (h) => { const s = h.replace('#', ''); return [0, 2, 4].map((i) => parseInt(s.slice(i, i + 2), 16)); };
const mix = (a, b, pct) => a.map((v, i) => Math.round(v + (b[i] - v) * pct / 100));

/** The full palette (every key a frame can use, as [r, g, b]) for a colorway name or a custom
 *  { light, mid, shade, mouth, limbs } object of CSS hex colours. */
export function paletteFor(color = 'babyblue') {
  const c = typeof color === 'string' ? PALETTE.colorways[color] : { ...PALETTE.colorways.babyblue, ...color };
  if (!c) throw new Error(`pixel-cloud: unknown colorway "${color}" (${COLORWAYS.join(', ')})`);
  const body = [hex(c.light), hex(c.mid), hex(c.shade)], storm = hex(PALETTE.storm);
  const pal = { u: body[0], v: body[1], w: body[2], K: hex(c.mouth), L: hex(c.limbs), k: body[0] };   // u v w: body light, mid, shade
  PALETTE.darkSteps.forEach((pct, level) => body.forEach((rgb, t) => { pal['abcdefghi'[level * 3 + t]] = mix(rgb, storm, pct); }));
  for (const [k, v] of Object.entries(PALETTE.fixed)) pal[k] = hex(v);
  return pal;
}

// ── frames: run-length strings -> canvases, cached per size, colour and frame ──
const decoded = new Map();
function decode(d, id) {
  const key = d.size + id;
  if (!decoded.has(key)) {
    const out = new Array(d.width * d.height); let i = 0;
    for (const [, ch, n] of d.frames[id].matchAll(/(\D)(\d*)/g)) for (let k = n ? +n : 1; k > 0; k--) out[i++] = ch;
    decoded.set(key, out);
  }
  return decoded.get(key);
}
const makeCanvas = (w, h) => {
  if (typeof OffscreenCanvas !== 'undefined') return new OffscreenCanvas(w, h);
  const c = document.createElement('canvas'); c.width = w; c.height = h; return c;
};
function paint(keys, w, h, pal) {
  const c = makeCanvas(w, h), g = c.getContext('2d'), img = g.createImageData(w, h);
  keys.forEach((ch, i) => { const rgb = pal[ch]; if (rgb) { img.data.set(rgb, i * 4); img.data[i * 4 + 3] = 255; } });
  g.putImageData(img, 0, 0);
  return c;
}
const frameCache = new Map();
function frameCanvas(d, id, pal, palKey) {
  const key = `${d.size}|${palKey}|${id}`;
  if (!frameCache.has(key)) frameCache.set(key, paint(decode(d, id), d.width, d.height, pal));
  return frameCache.get(key);
}
function itemCanvas(d, name, pal) {
  const key = `${d.size}|item|${name}`;
  if (!frameCache.has(key)) {
    const rows = d.items[name];
    if (!rows) throw new Error(`pixel-cloud: unknown item "${name}" (${Object.keys(d.items).join(', ')})`);
    frameCache.set(key, paint([...rows.join('')], rows[0].length, rows.length, pal));
  }
  return frameCache.get(key);
}

/** Draw a built-in item on its own (lying on the ground, in a shop...), bottom centre at (x, y). */
export function drawItem(ctx, name, x, y, { size = 'default', scale = 1 } = {}) {
  const d = dataFor(size), c = itemCanvas(d, name, paletteFor());
  const smooth = ctx.imageSmoothingEnabled; ctx.imageSmoothingEnabled = false;
  ctx.drawImage(c, Math.round(x - Math.floor(c.width / 2) * scale), Math.round(y - c.height * scale), c.width * scale, c.height * scale);
  ctx.imageSmoothingEnabled = smooth;
}

/**
 * Make a cloud. Options:
 *   size:  'default' (60 x 38 frames, about 29 px tall) or 'tiny' (36 x 28 frames, 15 px tall, 16 at most)
 *   color: a colorway name (COLORWAYS) or { light, mid, shade, mouth, limbs }
 *   item:  null, a built-in item name (ITEMS), or any image/canvas to carry in the pick-up animations
 *   anim:  the animation to start with (default 'idle')
 *   now:   a clock in milliseconds (default performance.now); pass your game's clock to keep it in step
 */
export function createCloud({ size = 'default', color = 'babyblue', item = null, anim = 'idle', now } = {}) {
  let d = dataFor(size), pal = paletteFor(color), palKey = JSON.stringify(color);
  const clock = now ?? (() => performance.now());
  let current = anim, start = clock(), once = false, then = null, facing = 'down', moving = false, carrying = false;
  // what a play-once animation hands over to when no `then` was given
  const AFTER = { pickup: 'show-item', 'take-item': 'show-item' };

  const total = (a) => a.ms.reduce((s, v) => s + v, 0);
  function frameIndex(a, t) {
    if (a.frames.length === 1) return 0;
    const sum = total(a);
    let e = t - start;
    if (once && e >= sum) return a.frames.length - 1;
    e = ((e % sum) + sum) % sum;
    let i = 0;
    while (i < a.ms.length - 1 && e >= a.ms[i]) e -= a.ms[i++];
    return i;
  }
  function advance(t) {           // a play-once animation that has finished hands over to `then`
    const a = d.anims[current];
    if (once && t - start >= total(a)) {
      const next = then, done = current; once = false; then = null;
      if (done === 'keep-item') carrying = true;             // it is on the head now
      if (typeof next === 'function') next(cloud);
      else play(next ?? AFTER[done] ?? standName());
    }
  }
  const standName = () => (carrying ? (facing === 'down' ? 'carry-item' : `carry-face-${facing}`)
                                    : (facing === 'down' ? 'idle' : `face-${facing}`));
  function play(name, opts = {}) {
    if (!d.anims[name]) throw new Error(`pixel-cloud: no animation "${name}" (see animationNames())`);
    const sameLoop = name === current && !once && !opts.once && !opts.restart;
    current = name; once = opts.once ?? d.anims[name].once; then = opts.then ?? null;
    if (!sameLoop) start = clock();
    moving = name.startsWith('walk-') || name.startsWith('carry-walk-');
    if (['basic', 'emote', 'expression', 'pickup'].includes(d.anims[name].group)) facing = 'down';   // these end facing you
    if (name.startsWith('carry-')) carrying = true;                       // carry-item, carry-walk-*, carry-face-*
    else if (['pickup', 'show-item', 'take-item', 'put-down'].includes(name)) carrying = false;
    return cloud;
  }

  const cloud = {
    get size() { return d.size; },
    get width() { return d.width; },
    get height() { return d.height; },
    get animation() { return current; },
    get facing() { return facing; },
    /** Is a play-once animation still running? */
    get busy() { return once; },
    /** Is it carrying something on its head? (set by keep-item; walking and standing then carry it along) */
    get carrying() { return carrying; },

    /** Play an animation. once: stop at the end (defaults per animation: jumps, gestures and the
     *  pick-up play once, the rest loop). then: what to play next (a name or a function), else stand. */
    play,

    /** Walk the way (dx, dy) points (8 directions), or stand facing the last way when both are 0.
     *  While carrying, the item rides on its head. Leaves a running play-once animation alone, and
     *  waits while it shows an item (until you play keep-item or put-down). Returns the direction. */
    move(dx, dy) {
      if (once || current === 'show-item') return facing;
      if (dx || dy) { facing = directionFor(dx, dy, facing); play(`${carrying ? 'carry-' : ''}walk-${facing}`); }
      else if (moving || current.startsWith('face-') || current.startsWith('carry-face-')) play(standName());
      return facing;
    },
    /** Stand facing a direction (the front view breathes: it plays 'idle'). */
    face(dir) { facing = dir; play(standName()); return cloud; },
    setColor(c) { pal = paletteFor(c); palKey = JSON.stringify(c); return cloud; },
    setItem(it) { item = it; return cloud; },
    /** Say whether it carries the item on its head (e.g. when a saved game starts with it). */
    setCarrying(on) { carrying = !!on; if (!once && !moving) play(standName()); return cloud; },
    setSize(s) { d = dataFor(s); if (!d.anims[current]) play('idle'); return cloud; },

    /** Where the carried item goes in the current frame, in frame pixels (or null when hidden):
     *  { x, y, front } with (x, y) the item's bottom centre. */
    anchor(t = clock()) {
      const a = d.anims[current], an = a.anchors && a.anchors[frameIndex(a, t)];
      return an ? { x: an[0], y: an[1], front: !!an[2] } : null;
    },
    /** The current frame as a canvas (for game engines that want textures). */
    frame(t = clock()) { const a = d.anims[current]; return frameCanvas(d, a.frames[frameIndex(a, t)], pal, palKey); },

    /** Draw with the feet at (x, y). scale: whole numbers keep the pixels crisp. */
    draw(ctx, x, y, { scale = 1, time } = {}) {
      const t = time ?? clock();
      advance(t);
      const a = d.anims[current], i = frameIndex(a, t);
      const fx = Math.round(x - (d.width / 2) * scale), fy = Math.round(y - d.height * scale);
      const an = a.anchors && a.anchors[i];
      let it = null;
      if (an && item) it = typeof item === 'string' ? itemCanvas(d, item, pal) : item;
      const drawItem = () => {
        const w = (it.naturalWidth ?? it.width), h = (it.naturalHeight ?? it.height);
        ctx.drawImage(it, fx + Math.floor(an[0] - w / 2) * scale, fy + (an[1] - h) * scale, w * scale, h * scale);
      };
      const smooth = ctx.imageSmoothingEnabled; ctx.imageSmoothingEnabled = false;
      if (it && !an[2]) drawItem();
      ctx.drawImage(frameCanvas(d, a.frames[i], pal, palKey), fx, fy, d.width * scale, d.height * scale);
      if (it && an[2]) drawItem();
      ctx.imageSmoothingEnabled = smooth;
    },
  };
  play(anim);
  return cloud;
}
