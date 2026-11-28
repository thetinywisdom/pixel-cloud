"""Packages the pixel cloud for reuse.
    python3 export.py        the default size  -> dist/
    python3 export.py tiny   the tiny size     -> dist/tiny/   (run after the default one)
Writes cloud.css, PNG sprite sheets (+ JSON timing), app files, examples and the source."""
import contextlib, io, json, os, shutil, sys
SIZE = sys.argv[1] if len(sys.argv) > 1 else "default"
HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    if SIZE == "tiny":
        sys.path.insert(0, os.path.join(HERE, "tiny")); sys.path.insert(0, HERE)
        import tinyanim as anim
    else:
        import anim
for _n in ("PROPS anchor_of item_shadow item_css PICKUP FULL_STEPS timeline STORM DARK_STEPS DARK_VARS_CSS ANIMS EMOTES "
           "EXPRESSIONS ALL_ANIMS VIEWS COLORS FX_COLORS W H pose compose_turn walk_pose shadows kf WALK_DUR").split():
    globals()[_n] = getattr(anim, _n)
from build import MM
from PIL import Image

OUT = "dist" if SIZE == "default" else "dist/tiny"
if SIZE == "default":      # keep a tiny export that is already there
    for _p in os.listdir(OUT) if os.path.isdir(OUT) else []:
        if _p != "tiny": shutil.rmtree(f"{OUT}/{_p}") if os.path.isdir(f"{OUT}/{_p}") else os.remove(f"{OUT}/{_p}")
else:
    shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(f"{OUT}/png", exist_ok=True); os.makedirs(f"{OUT}/source", exist_ok=True)

DIRS = {0: "down", 45: "down-right", 90: "right", 135: "up-right",
        180: "up", 225: "up-left", 270: "left", 315: "down-left"}

# ── frames: name -> list of (grid, ms) ──
def timed(frames, dur):
    pcts = [p for p, _ in frames] + [100]
    return [(g, round((pcts[i + 1] - pcts[i]) / 100 * dur * 1000)) for i, (_, g) in enumerate(frames)]

SETS = {}
for key, title, desc, dur, frames in ALL_ANIMS:
    SETS[key] = timed([(p, pose(k)) for p, k in frames], dur)
# Item anchors for the pick-up clips: one entry per frame, None while the item is hidden.
ANCHORS = {key: [anchor_of(k) for _, k in frames] for key, _, _, _, frames in PICKUP}
BAKE_ITEMS = ("pebble",)      # also export these items drawn into the pick-up frames, as ready-made examples
for item in BAKE_ITEMS:
    anim.ITEM = item
    for key, title, desc, dur, frames in PICKUP:
        SETS[f"{key}-{item}"] = timed([(p, pose(k)) for p, k in frames], dur)
    anim.ITEM = None
for t, d in DIRS.items():
    SETS[f"walk-{d}"] = timed([(p * 25, walk_pose(t, p)) for p in range(4)], WALK_DUR)
    SETS[f"face-{d}"] = [(compose_turn(t), 0)]
SETS["turn"] = timed([(i * 12.5, compose_turn(t)) for i, (t, _) in enumerate(VIEWS)], 2.4)
# Carrying something on its head: the same walks and views, plus an item anchor on top of the head.
def with_anchor(fn):
    anim.ANCHOR = None; g = fn()
    return g, (dict(anim.ANCHOR) if anim.ANCHOR else None)
for t, d in DIRS.items():
    fr = [with_anchor(lambda p=p: walk_pose(t, p, head=True)) for p in range(4)]
    SETS[f"carry-walk-{d}"] = timed([(p * 25, g) for p, (g, _) in enumerate(fr)], WALK_DUR); ANCHORS[f"carry-walk-{d}"] = [a for _, a in fr]
    g, a = with_anchor(lambda: compose_turn(t, head=True)); SETS[f"carry-face-{d}"] = [(g, 0)]; ANCHORS[f"carry-face-{d}"] = [a]
fr = [with_anchor(lambda t=t: compose_turn(t, head=True)) for t, _ in VIEWS]
SETS["carry-turn"] = timed([(i * 12.5, g) for i, (g, _) in enumerate(fr)], 2.4); ANCHORS["carry-turn"] = [a for _, a in fr]

# ── cloud.css ──
def mm_vars(c): return f"--t1: {c[2]}; --t2: {c[3]}; --t3: {c[4]}; --k: {c[5]}; --limb: {c[6]};"
BB = next(c for c in MM if c[0] == "babyblue")
css = [f"""/* Pixel cloud · pure CSS sprite
   Usage:  <div class="cloud cloud--idle"></div>
   Size:   set --cloud-px (one sprite pixel) on .cloud or any parent. Default 4px; use whole numbers.
   Color:  add a colorway class, e.g. cloud--lavender, or set --t1 --t2 --t3 --k --limb yourself.
   Box:    the element is {W} x {H} sprite pixels; feet touch the bottom edge. */
.cloud {{
  {mm_vars(BB)}
  {" ".join(f"{k}: {v};" for k, v in FX_COLORS.items())}
  {DARK_VARS_CSS}
  position: relative; display: inline-block;
  font-size: var(--cloud-px, 4px);
  width: {W}em; height: {H}em;
}}
.cloud::before {{
  content: ""; position: absolute; left: -1em; top: -1em; width: 1em; height: 1em;
  box-shadow: {shadows(SETS['idle'][0][0], COLORS)};
}}
.cloud--paused::before {{ animation-play-state: paused !important; }}
@media (prefers-reduced-motion: reduce) {{ .cloud::before {{ animation-play-state: paused; }} }}
"""]
for c in MM:
    css.append(f".cloud--{c[0]} {{ {mm_vars(c)} }}")
for name, frames in SETS.items():
    total = sum(ms for _, ms in frames)
    if total == 0:
        css.append(f".cloud--{name}::before {{ box-shadow: {shadows(frames[0][0], COLORS)}; animation: none; }}")
        continue
    acc, kfs = 0, []
    for g, ms in frames:
        kfs.append((round(acc / total * 100, 3), shadows(g, COLORS))); acc += ms
    css.append(f".cloud--{name}::before {{ box-shadow: {kfs[0][1]}; animation: cloud-{name} {total / 1000}s step-end infinite; }}\n"
               + kf("cloud-" + name, kfs))
# Item overlay: <div class="cloud cloud--pickup"><i class="cloud__item cloud__item--pebble"></i></div>
css.append("""/* Item overlay for the pick-up clips. Put <i class="cloud__item cloud__item--NAME"></i> inside .cloud.
   For your own picture, use <i class="cloud__item"><img src="..." alt=""></i> and size the img in em. */
.cloud::before { z-index: 1; }
.cloud__item { position: absolute; left: 0; top: 0; width: 0; height: 0; --odd: 0; opacity: 0; }
.cloud__item::before { content: ""; position: absolute; left: -1em; top: -1em; width: 1em; height: 1em; }
.cloud__item > img { position: absolute; left: 0; bottom: 0; transform: translateX(-50%); image-rendering: pixelated; }
.cloud--paused .cloud__item { animation-play-state: paused !important; }""")
for n, rows in PROPS.items():
    css.append(f".cloud__item--{n} {{ --odd: {len(rows[0]) % 2}; }}\n.cloud__item--{n}::before {{ box-shadow: {item_shadow(n)}; }}")
for key in ANCHORS:
    total = sum(ms for _, ms in SETS[key])
    if not total:             # a still (carry-face-*): no animation
        css.append(f".cloud--{key} .cloud__item {{ {item_css(ANCHORS[key][0])} animation: none; }}"); continue
    acc, lines = 0, []
    for (g, ms), a in zip(SETS[key], ANCHORS[key]):
        lines.append(f"  {round(acc / total * 100, 3)}% {{ {item_css(a)} }}"); acc += ms
    css.append(f".cloud--{key} .cloud__item {{ {item_css(ANCHORS[key][0])} animation: cloud-item-{key} {total / 1000}s step-end infinite; }}\n"
               f"@keyframes cloud-item-{key} {{\n" + "\n".join(lines) + "\n}")
open(f"{OUT}/cloud.css", "w").write("\n".join(css) + "\n")

# ── PNG sprite sheets, one folder per colorway ──
def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def to_img(g, pal):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); px = im.load()
    for y, row in enumerate(g):
        for x, ch in enumerate(row):
            if ch in COLORS: px[x, y] = pal[COLORS[ch]] + (255,)
    return im
def sheet(rows, pal, scale):
    cols = max(len(r) for r in rows)
    im = Image.new("RGBA", (cols * W, len(rows) * H), (0, 0, 0, 0))
    for j, r in enumerate(rows):
        for i, g in enumerate(r): im.paste(to_img(g, pal), (i * W, j * H))
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST) if scale > 1 else im

LAYOUT = {
    "walk-8dir": [f"walk-{d}" for d in DIRS.values()],
    "face-8dir": ["turn"],
    "actions": [k for k, *_ in ANIMS],
    "emotes": [k for k, *_ in EMOTES],
    "expressions": [k for k, *_ in EXPRESSIONS],
    "pickup": [k for k, *_ in PICKUP],
    "carry-walk-8dir": [f"carry-walk-{d}" for d in DIRS.values()],
    "carry-face-8dir": ["carry-turn"],
}
for item in BAKE_ITEMS:
    LAYOUT[f"pickup-{item}"] = [f"{k}-{item}" for k, *_ in PICKUP]
meta = {"frameWidth": W, "frameHeight": H, "note": "Sizes are for the 1x sheets. 4x sheets multiply by 4. "
        "Scale with nearest-neighbor filtering to keep pixels crisp.", "sheets": {}}
for sname, names in LAYOUT.items():
    meta["sheets"][sname] = {"file": f"{sname}.png", "rows": [
        dict({"name": n, "row": j, "frames": len(SETS[n]), "durationsMs": [ms for _, ms in SETS[n]]},
             **({"itemAnchors": ANCHORS[n]} if n in ANCHORS else {}))
        for j, n in enumerate(names)]}
meta["itemAnchors"] = ("For the pick-up clips, itemAnchors has one entry per frame: x is the item's horizontal "
                       "center and y the row just below its bottom edge, both in 1x frame pixels from the top left. "
                       "layer says whether to draw the item in front of or behind the cloud. null means hidden.")
for c in MM:
    pal = {"--t1": hexrgb(c[2]), "--t2": hexrgb(c[3]), "--t3": hexrgb(c[4]), "--k": hexrgb(c[5]), "--limb": hexrgb(c[6])}
    pal.update({k: hexrgb(v) for k, v in FX_COLORS.items()})
    for l, pct in enumerate(DARK_STEPS):      # same mixes the CSS makes with color-mix()
        for t in (1, 2, 3):
            a, b = pal[f"--t{t}"], hexrgb(STORM)
            pal[f"--t{t}{'abc'[l]}"] = tuple(int(a[i] + (b[i] - a[i]) * pct / 100 + 0.5) for i in range(3))
    d = f"{OUT}/png/{c[0]}"; os.makedirs(d, exist_ok=True)
    for sname, names in LAYOUT.items():
        rows = [[g for g, _ in SETS[n]] for n in names]
        sheet(rows, pal, 1).save(f"{d}/{sname}.png")
        sheet(rows, pal, 4).save(f"{d}/{sname}@4x.png")
FXPAL = {k: hexrgb(v) for k, v in FX_COLORS.items()}
def item_img(name, scale=1):
    rows = PROPS[name]
    im = Image.new("RGBA", (len(rows[0]), len(rows)), (0, 0, 0, 0)); px = im.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".": px[x, y] = FXPAL[COLORS[ch]] + (255,)
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST) if scale > 1 else im
os.makedirs(f"{OUT}/png/items", exist_ok=True)
for n in PROPS:
    item_img(n).save(f"{OUT}/png/items/{n}.png"); item_img(n, 4).save(f"{OUT}/png/items/{n}@4x.png")
json.dump(meta, open(f"{OUT}/png/sheets.json", "w"), indent=2)

# ── examples ──
open(f"{OUT}/example.html", "w").write("""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cloud CSS example</title>
<link rel="stylesheet" href="cloud.css">
<style>
  body { margin: 0; padding: 24px; font: 14px/1.5 system-ui, sans-serif; background: #fff; color: #222;
         display: flex; flex-wrap: wrap; gap: 24px; }
  figure { margin: 0; text-align: center; } code { background: #f2f2f6; padding: 1px 4px; }
</style></head><body>
  <figure><div class="cloud cloud--idle"></div><figcaption><code>cloud--idle</code></figcaption></figure>
  <figure><div class="cloud cloud--walk-right"></div><figcaption><code>cloud--walk-right</code></figcaption></figure>
  <figure><div class="cloud cloud--wave cloud--strawberry"></div><figcaption><code>cloud--wave cloud--strawberry</code></figcaption></figure>
  <figure style="--cloud-px: 6px"><div class="cloud cloud--turn"></div><figcaption><code>cloud--turn</code> at 6px</figcaption></figure>
</body></html>
""")
open(f"{OUT}/example-game.html", "w").write("""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cloud walk demo</title>
<link rel="stylesheet" href="cloud.css">
<style>
  html, body { height: 100%; margin: 0; background: #fff; font: 14px system-ui, sans-serif; }
  #world { position: relative; height: 100%; overflow: hidden; }
  #hero { position: absolute; --cloud-px: 3px; transform: translate(-50%, -100%); }
  p { position: absolute; left: 12px; top: 8px; color: #667; margin: 0; }
</style></head><body>
<div id="world"><p>Arrow keys or WASD to walk</p><div id="hero" class="cloud cloud--face-down"></div></div>
<script>
// Picks the walk/face class from the input direction; the CSS does all the drawing.
const hero = document.getElementById('hero'), world = document.getElementById('world');
const keys = new Set(); let x = innerWidth / 2, y = innerHeight / 2, facing = 'down';
const NAMES = { '0,1': 'down', '1,1': 'down-right', '1,0': 'right', '1,-1': 'up-right',
                '0,-1': 'up', '-1,-1': 'up-left', '-1,0': 'left', '-1,1': 'down-left' };
addEventListener('keydown', e => { keys.add(e.key.toLowerCase()); if (e.key.startsWith('Arrow')) e.preventDefault(); });
addEventListener('keyup', e => keys.delete(e.key.toLowerCase()));
let last = performance.now();
function tick(now) {
  const dt = (now - last) / 1000; last = now;
  const dx = (keys.has('arrowright') || keys.has('d')) - (keys.has('arrowleft') || keys.has('a'));
  const dy = (keys.has('arrowdown') || keys.has('s')) - (keys.has('arrowup') || keys.has('w'));
  const moving = dx || dy;
  if (moving) {
    facing = NAMES[dx + ',' + dy];
    const speed = 110 / Math.hypot(dx, dy);
    x = Math.max(0, Math.min(world.clientWidth, x + dx * speed * dt));
    y = Math.max(120, Math.min(world.clientHeight, y + dy * speed * dt));
  }
  const cls = 'cloud cloud--' + (moving ? 'walk-' : 'face-') + facing;
  if (hero.className !== cls) hero.className = cls;
  hero.style.left = Math.round(x) + 'px'; hero.style.top = Math.round(y) + 'px';
  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);
</script></body></html>
""")

# ── app assets: one animated file per animation, transparent, pre-scaled so they stay crisp ──
APP_SCALE = 8            # 60x38 sprite pixels -> 480x304 image pixels
ONCE = {"jump", "thumb", "peace", "point", "shrug", "sit", "pickup", "keep-item", "take-item", "put-down", "surprise", "spin", "turn"}
def frames_rgba(name, pal):
    return [to_img(g, pal).resize((W * APP_SCALE, H * APP_SCALE), Image.NEAREST) for g, _ in SETS[name]]
def pixels(im):
    return im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
def save_gif(frames, durs, path):
    colors = sorted({px for f in frames for px in set(pixels(f)) if px[3]})
    lut = {c: i + 1 for i, c in enumerate(colors)}       # index 0 = transparent
    flat = [0, 0, 0] + [v for c in colors for v in c[:3]]
    out = []
    for f in frames:
        p = Image.new("P", f.size, 0); p.putpalette(flat + [0] * (768 - len(flat)))
        p.putdata([lut.get(px, 0) if px[3] else 0 for px in pixels(f)])
        out.append(p)
    kw = dict(transparency=0, disposal=2, optimize=False)
    if len(out) == 1: out[0].save(path, **kw)
    else: out[0].save(path, save_all=True, append_images=out[1:], duration=durs, loop=0, **kw)
app_meta = {"scale": APP_SCALE, "width": W * APP_SCALE, "height": H * APP_SCALE,
            "note": "Feet sit on the bottom edge, body centered. Files loop forever; 'playOnce' marks the ones "
                    "meant to run a single time before going back to idle.", "animations": {}}
for c in MM:
    pal = {"--t1": hexrgb(c[2]), "--t2": hexrgb(c[3]), "--t3": hexrgb(c[4]), "--k": hexrgb(c[5]), "--limb": hexrgb(c[6])}
    pal.update({k: hexrgb(v) for k, v in FX_COLORS.items()})
    for l, pct in enumerate(DARK_STEPS):
        for t in (1, 2, 3):
            a, b = pal[f"--t{t}"], hexrgb(STORM)
            pal[f"--t{t}{'abc'[l]}"] = tuple(int(a[i] + (b[i] - a[i]) * pct / 100 + 0.5) for i in range(3))
    for fmt in ("apng", "webp", "gif", "still"): os.makedirs(f"{OUT}/app/{c[0]}/{fmt}", exist_ok=True)
    for name in SETS:
        fr = frames_rgba(name, pal); durs = [ms for _, ms in SETS[name]]
        base = f"{OUT}/app/{c[0]}"
        fr[0].save(f"{base}/still/{name}.png")
        if len(fr) == 1:
            continue                                   # standing views are stills only
        fr[0].save(f"{base}/apng/{name}.png", save_all=True, append_images=fr[1:], duration=durs, loop=0,
                   disposal=1, blend=0)
        fr[0].save(f"{base}/webp/{name}.webp", save_all=True, append_images=fr[1:], duration=durs, loop=0,
                   lossless=True, method=4)
        save_gif(fr, durs, f"{base}/gif/{name}.gif")
        app_meta["animations"][name] = {"frames": len(fr), "durationsMs": durs, "totalMs": sum(durs),
                                        "playOnce": name in ONCE or name.rsplit("-", 1)[0] in ONCE}
        if name in ANCHORS:   # in image pixels of these files
            app_meta["animations"][name]["itemAnchors"] = [
                a and {"x": a["x"] * APP_SCALE, "y": a["y"] * APP_SCALE, "layer": a["layer"]} for a in ANCHORS[name]]
os.makedirs(f"{OUT}/app/items", exist_ok=True)
for n in PROPS: item_img(n, APP_SCALE).save(f"{OUT}/app/items/{n}.png")
app_meta["itemAnchors"] = ("Pick-up clips carry itemAnchors, one per frame, in pixels of these files: draw your item "
                           "with its bottom-center at (x, y), in front of or behind the cloud as 'layer' says; null = hidden. "
                           "Frame N starts after the sum of the durations before it. For pixel-art items, snap the item's "
                           f"left edge down to a multiple of {APP_SCALE} px (one sprite pixel) so it sits on the cloud's pixel grid.")
json.dump(app_meta, open(f"{OUT}/app/animations.json", "w"), indent=2)

def handoff():
    # ── handoff: the pick-up sequence in the prototype's layout (51 x 34 cells, anchor 24.5, 31) ──
    HX, HY, HW, HH, HS = 5, 6, 51, 34, 8       # crop offset inside the 60 x 38 frame, cell size, enlargement
    HNAMES = ["stand_front", "turn_45", "turn_90", "turn_135", "back", "look_down", "squat", "reach", "grab", "rise",
              "hold_back", "turn_on_225", "turn_on_270", "turn_on_315", "show_1", "show_2", "show_3",
              "lift_halfway", "place_on_head", "settle", "carry_1", "carry_2", "carry_3", "carry_4"]
    HSTEPS = anim.PICKUP_STEPS[:-1] + [(600, anim.SHOW_STEPS[0][1])] + anim.SHOW_STEPS[::-1] + anim.KEEP_STEPS[1:] + anim.CARRY_STEPS
    HCLIPS = {"pickup": [1, 14], "show (loop)": [15, 17], "keep": [18, 20], "carry (loop)": [21, 24]}
    assert len(HNAMES) == len(HSTEPS)
    hd = f"{OUT}/handoff/item-pickup"
    for sub in ("frames", "frames@8x", "frames-with-pebble"): os.makedirs(f"{hd}/{sub}", exist_ok=True)
    bb = next(c for c in MM if c[0] == "babyblue")
    hpal = {"--t1": hexrgb(bb[2]), "--t2": hexrgb(bb[3]), "--t3": hexrgb(bb[4]), "--k": hexrgb(bb[5]), "--limb": hexrgb(bb[6])}
    hpal.update(FXPAL)
    def cell(g):
        full = Image.new("RGBA", (W, H + 2), (0, 0, 0, 0)); full.paste(to_img(g, hpal), (0, 0))
        lost = full.copy(); lost.paste((0, 0, 0, 0), (HX, HY, HX + HW, HY + HH))
        assert lost.getbbox() is None, "a frame has pixels outside the 51 x 34 cell"
        return full.crop((HX, HY, HX + HW, HY + HH))
    plain, baked, tl = [], [], []
    for i, (name, (ms, k)) in enumerate(zip(HNAMES, HSTEPS), 1):
        anim.ITEM = None; a = anchor_of(k); plain.append(cell(pose(k)))
        anim.ITEM = "pebble"; baked.append(cell(pose(k))); anim.ITEM = None
        fn = f"{i:02d}_{name}.png"
        plain[-1].save(f"{hd}/frames/{fn}"); baked[-1].save(f"{hd}/frames-with-pebble/{fn}")
        plain[-1].resize((HW * HS, HH * HS), Image.NEAREST).save(f"{hd}/frames@8x/{fn}")
        tl.append({"index": i, "name": name, "file": f"frames/{fn}", "sheetX": (i - 1) * HW, "durationMs": ms,
                   "clip": next(c for c, (a0, a1) in HCLIPS.items() if a0 <= i <= a1),
                   "itemAnchor": a and {"x": a["x"] - HX, "y": a["y"] - HY, "layer": a["layer"]}})
    def strip(frames, scale=1):
        im = Image.new("RGBA", (HW * len(frames), HH), (0, 0, 0, 0))
        for i, f in enumerate(frames): im.paste(f, (i * HW, 0))
        return im.resize((im.width * scale, im.height * scale), Image.NEAREST) if scale > 1 else im
    strip(plain).save(f"{hd}/item-pickup_sheet.png"); strip(plain, HS).save(f"{hd}/item-pickup_sheet@8x.png")
    strip(baked, HS).save(f"{hd}/item-pickup_sheet_with-pebble@8x.png")
    grass = []
    for f in baked:
        bg = Image.new("RGBA", (HW, HH), (155, 208, 119, 255)); bg.alpha_composite(f)
        grass.append(bg.resize((HW * 6, HH * 6), Image.NEAREST).convert("P", palette=Image.ADAPTIVE, colors=32))
    grass[0].save(f"{hd}/item-pickup_preview.gif", save_all=True, append_images=grass[1:],
                  duration=[ms for ms, _ in HSTEPS], loop=0)
    json.dump({"animation": "item-pickup", "cellSize": [HW, HH], "frameCount": len(tl),
               "totalMs": sum(ms for ms, _ in HSTEPS),
               "anchor": {"x": 24.5, "y": 31, "meaning": "point between the feet, on the ground line; same in every cell"},
               "itemAnchor": "Where to draw the item in each frame: x is its horizontal center, y the row just below its "
                             "bottom edge, in cell pixels. layer = front or behind the cloud. null = hidden.",
               "clips": HCLIPS, "frames": tl}, open(f"{hd}/timeline.json", "w"), indent=2)
    open(f"{hd}/README.md", "w").write(f"""# Item pickup: redrawn frames

    The pick-up sequence in the same layout as the original handoff: **{HW} x {HH} px cells, anchor (24.5, 31)**,
    transparent PNG, same palette. {len(tl)} frames, {sum(ms for ms, _ in HSTEPS) / 1000:.2f} s if played straight through.

    The frames in `frames/` contain **no item**. `timeline.json` gives an `itemAnchor` for every frame, so the game
    can draw any item there: on the ground between the feet, in the mitten, or on the head. `frames-with-pebble/`
    and the preview GIF show the result with the pebble.

    ## What changed from the stand-in frames

    - The back-view squat, reach, grab and rise are drawn from the character model: the body drops and squashes,
      the knees go out, and both hands come down to the item under the body.
    - A "look down" frame was added after the cloud turns its back.
    - The cloud carries on round to face you (225, 270, 315 degrees) instead of turning back the way it came, so
      the hand holding the item is on the near side and the item stays visible through the turn.
    - One item size everywhere (the pebble is 4 x 3 px).
    - An in-between frame was added for lifting the item to the head, plus a settle frame.

    ## Clips

    | Clip | Frames | Use |
    |---|---|---|
    | pickup | {HCLIPS['pickup'][0]}-{HCLIPS['pickup'][1]} | Play once |
    | show | {HCLIPS['show (loop)'][0]}-{HCLIPS['show (loop)'][1]} | Loop while the cloud talks |
    | keep | {HCLIPS['keep'][0]}-{HCLIPS['keep'][1]} | Play once if the user keeps the item |
    | carry | {HCLIPS['carry (loop)'][0]}-{HCLIPS['carry (loop)'][1]} | Loop instead of idle while it carries the item |
    """)

if SIZE == "default": handoff()

# ── source ──
for f in ("engine.py", "build.py", "anim.py", "export.py") + (("tinyanim.py",) if SIZE == "tiny" else ()):
    src = os.path.join(HERE, f) if os.path.exists(os.path.join(HERE, f)) else os.path.join(HERE, "tiny", f)
    shutil.copy(src, f"{OUT}/source/{f}")

names = list(SETS)
open(f"{OUT}/README.md", "w").write(f"""# Pixel cloud

A pixel-art cloud character in four reusable forms.

There are two sizes. This folder is the **default** size (60 x 38 frames, about 29 px tall). The
**tiny** cloud, sized for small pixel towns (36 x 28 frames, 15 px tall standing, 16 at most), is in
`tiny/`, with the same animations, names and formats.

## 1. CSS (web pages, CSS-only)

Copy `cloud.css` into your project and link it. Then:

```html
<div class="cloud cloud--idle"></div>
```

- One class picks the animation: {", ".join("`cloud--" + n + "`" for n in names)}.
- `walk-<dir>` walks and `face-<dir>` stands still facing that way. Directions: {", ".join(DIRS.values())}.
- Size: `--cloud-px` sets one sprite pixel (default `4px`, use whole numbers). The box is {W} x {H} sprite pixels with the feet on the bottom edge.
- The storm looks (angry, confused) darken the active colorway with `color-mix()`, so they work in every color.
- Symbols (hearts, sparkles, the star, rain, lightning) use fixed colors: `--gold`, `--gold-hi`, `--red`, `--drop`. Override them on `.cloud` if you like.
- Color: add `cloud--babyblue` (default), {", ".join("`cloud--" + c[0] + "`" for c in MM if c[0] != "babyblue")}, or set `--t1 --t2 --t3 --k --limb` yourself.
- Pause: add `cloud--paused`.

`example.html` shows the classes. `example-game.html` adds about 30 lines of JavaScript so arrow keys or WASD walk the cloud in 8 directions.

The CSS file is large (every frame is written out as box-shadows). For a game with many sprites on screen, use the PNGs.

## 2. PNG sprite sheets (game engines)

`png/<colorway>/` has seven sheets, each at 1x (`.png`) and 4x (`@4x.png`):

| Sheet | Rows | Columns |
|---|---|---|
| `walk-8dir` | 8 directions: {", ".join(DIRS.values())} | 4 walk frames |
| `face-8dir` | 1 | 8 standing views, turning from front through right, back and left |
| `actions` | {", ".join(k for k, *_ in ANIMS)} | frames of that animation (rows are padded with empty cells) |
| `emotes` | {", ".join(k for k, *_ in EMOTES)} | same layout |
| `expressions` | {", ".join(k for k, *_ in EXPRESSIONS)} | same layout |
| `pickup` | {", ".join(k for k, *_ in PICKUP)} | same layout, no item drawn in |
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
  app files multiply by {APP_SCALE}; snapping the left edge to a multiple of {APP_SCALE} px keeps pixel-art items
  on the cloud's pixel grid.
- Sample items are in `png/items/` and `app/items/`: {", ".join(PROPS)}. Items up to about 8 sprite pixels
  wide (4 for the tiny size) look right; wider ones get covered by the legs while on the ground.
- In CSS, add the item as a child: `<div class="cloud cloud--pickup"><i class="cloud__item cloud__item--pebble"></i></div>`,
  or put your own `<img>` inside `<i class="cloud__item">`.
- Ready-made example with the pebble drawn in: the pick-up clips with `-pebble` added to their names
  (`pickup-pebble`, `show-item-pebble`, `put-down-pebble` ...; sheet `pickup-pebble`). To bake other items the same way, add
  them to `BAKE_ITEMS` in `source/export.py`; to draw a new item, add it to `PROPS` in `source/anim.py`.

## 3. App assets (iOS and Android apps, any framework)

`app/<colorway>/` has one file per animation with a transparent background, already scaled up {APP_SCALE}x
({W * APP_SCALE} x {H * APP_SCALE} pixels) so it stays sharp without any special image settings:

| Folder | Format | Use it when |
|---|---|---|
| `apng/` | Animated PNG | First choice on iOS and in Flutter. Full quality. |
| `webp/` | Animated WebP (lossless) | First choice on Android and in React Native (expo-image). Smallest files. |
| `gif/` | GIF | Fallback that works everywhere. |
| `still/` | PNG | First frame of every animation, plus the 8 standing views (`face-<dir>`). |

`app/animations.json` lists each animation's frame count, per-frame timing, total length and whether it is meant
to play once (`playOnce`) or loop. The files themselves loop forever; to play one once, show it for `totalMs`
and then switch back to `idle`.

Display them at 1/3 of their pixel size or smaller on a phone ({W * APP_SCALE // 3} x {H * APP_SCALE // 3} points) and they will be pixel-sharp
on every screen. To change the scale, edit `APP_SCALE` in `source/export.py`.

## 4. Source (regenerate after changes)

`source/` holds the Python that draws everything. Python 3 and Pillow are needed:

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
""")
print("done")

if SIZE == "tiny":
    open(f"{OUT}/README.md", "w").write(f"""# Pixel cloud: tiny

The town-sized cloud: **15 px tall standing, 16 px at most** (breathing in), about 18 px wide, for pixel
worlds where a person is around 5 x 15 px. Every animation of the default size is here, drawn natively at
this size (not shrunk), with the same names, timings and item anchors.

- **Frames are {W} x {H} px.** The feet are on the bottom row and the body is centred on column {W // 2}, so
  anchor each frame at ({W // 2}, {H}): its bottom-centre. The extra room above is for jumps, raised hands and
  the little symbols (hearts, Zs, the question mark).
- Everything works like the default kit (see `../README.md`): `cloud.css`, `png/<colorway>/` sheets with
  `png/sheets.json`, `app/<colorway>/` animated files with `app/animations.json`, and the items.
- Items are tiny too (`png/items/`): {", ".join(PROPS)}, 2 to 3 px wide. Draw any item at the item anchors.
- To change it: the tiny drawing rules (sizes, mittens, gestures, mouths, symbols, items) are in
  `source/tinyanim.py`; the animations themselves come from `source/anim.py`, shared with the default size.
  Rebuild with `python3 export.py && python3 export.py tiny`.
""")
