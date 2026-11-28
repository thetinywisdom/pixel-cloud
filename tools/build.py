"""Cloud Crew: basic clouds (mouth only) with limb variations, in two body styles.
Run: python3 build.py   (needs engine.py next to it)"""
import html
from engine import blob, stamp, mirror, shadows, from_strings, show

def line(g, x0, y0, x1, y1, ch, thick=1):
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        for t in range(thick):
            if 0 <= y0 < len(g) and 0 <= x0 + t < len(g[0]) and g[y0][x0 + t] == ".":
                g[y0][x0 + t] = ch
        if x0 == x1 and y0 == y1: break
        e2 = 2 * err
        if e2 >= dy: err += dy; x0 += sx
        if e2 <= dx: err += dx; y0 += sy

def blank(W, H): return [["."] * W for _ in range(H)]
def paste(dst, src, ox, oy):
    for y, row in enumerate(src):
        for x, ch in enumerate(row):
            if ch != "." and 0 <= y + oy < len(dst) and 0 <= x + ox < len(dst[0]):
                dst[y + oy][x + ox] = ch

def side(g, row, left=True):
    xs = [x for x, c in enumerate(g[row]) if c != "."]
    return (min(xs) - 1) if left else (max(xs) + 1)

# ───────────── style A: Puff body, 8-bit, hand-placed, 3 colors ─────────────
PUFF = from_strings([
    ".......KKKK.......",
    ".....KKWWWWKK.....",
    "....KWWWWWWWWKKK..",
    "..KKWWWWWWWWWWWWK.",
    ".KWWWWWWWWWWWWWWWK",
    "KWWWWWWWWWWWWWWWWK",
    "KWWWWWWWWWWWWWWWWK",
    "KWWWWWWKWWKWWWWWBK",
    "KBWWWWWWKKWWWWWWBK",
    ".KBBWWWWWWWWWWBBK.",
    "..KKBBBBBBBBBBKK..",
    "....KKKKKKKKKK....",
])
A = dict(W=28, H=19, bx=5, body=lambda f: PUFF, shoulder=6, limb="K", thick=1,
         legs_x=(10, 15), hand=[".K.", "KWK", ".K."],
         shoeL=[".KKK", "KKKK"], shoeR=["KKK.", "KKKK"], shoe_dx=(-2, 0),
         poses={"rest": ((-2, 2), (-3, 3)), "lift": ((-2, 1), (-3, 1)),
                "up": ((-2, -2), (-3, -3)), "wave": ((-1, -3), (-1, -5))},
         colors={"K": "--k", "W": "--w", "B": "--b"})

# ───────────── style B: Nimbus body, 16-bit, auto-shaded from circles ─────────────
NP = [(17, 17, 14, 4.5), (9, 13, 6), (16, 9, 7.5), (24, 11, 6), (28, 15, 4.5), (5, 16, 4)]
def cloud_body(f, **kw):
    sx, sy = {"n": (1, 1), "t": (.95, 1.07), "s": (1.05, .9)}[f]
    g = blob(34, 22, NP, base=21, sx=sx, sy=sy, ax=17, **kw)
    my = round(21 - (21 - 13) * sy)
    stamp(g, ["K....K", ".KKKK."], 14, my)
    return g
nimbus = lambda f: cloud_body(f, tones=5)
B = dict(W=48, H=30, bx=7, body=nimbus, shoulder=14, limb="o", thick=1,
         legs_x=(18, 27), legs_thick=2,
         hand=[".ooo.", "o112o", "o123o", "o233o", ".ooo."],
         shoeL=[".ooo", "oooo"], shoeR=["ooo.", "oooo"], shoe_dx=(-2, 0),
         poses={"rest": ((-3, 3), (-4, 5)), "lift": ((-3, 1), (-5, 1)),
                "up": ((-3, -3), (-4, -5)), "wave": ((-2, -3), (-3, -6))},
         colors={"o": "--o", "1": "--t1", "2": "--t2", "3": "--t3", "4": "--t4", "5": "--t5", "K": "--k"})

# ───────────── four more art styles on the same rig ─────────────
C = dict(B, body=lambda f: cloud_body(f, tones=3, dither=True, bias=.18),
         hand=[".ooo.", "o111o", "o122o", "o223o", ".ooo."],
         colors={"o": "--o", "1": "--t1", "2": "--t2", "3": "--t3", "K": "--k"})
D = dict(B, body=lambda f: cloud_body(f, tones=2, dither=True, bias=.4),
         hand=[".ooo.", "o111o", "o111o", "o121o", ".ooo."],
         colors={"o": "--o", "1": "--t1", "2": "--t2", "K": "--k"})
E = dict(B, body=lambda f: cloud_body(f, tones=3, outline=None, bias=-.08),
         limb="L", hand=[".111.", "11112", "11122", "12222", ".222."],
         shoeL=[".LLL", "LLLL"], shoeR=["LLL.", "LLLL"],
         colors={"1": "--t1", "2": "--t2", "3": "--t3", "K": "--k", "L": "--limb"})
F = dict(B, body=lambda f: cloud_body(f, tones=5, selout=True, light=(-.6, -.7, .4)),
         hand=[".uuu.", "u112o", "u123o", "o234o", ".ooo."],
         colors={"o": "--o", "u": "--o-lit", "1": "--t1", "2": "--t2", "3": "--t3", "4": "--t4", "5": "--t5", "K": "--k"})

def extrude(g, d=3):
    """Pushes the cloud down d pixels to make a solid side face under the top face."""
    H, W = len(g), len(g[0])
    mask = [[False] * W for _ in range(H + d)]
    for y in range(H):
        for x in range(W):
            if g[y][x] != ".":
                for k in range(d + 1): mask[y + k][x] = True
    out = [["."] * W for _ in range(H + d)]
    for y in range(H + d):
        for x in range(W):
            if mask[y][x]:
                edge = any(not (0 <= x + dx < W and 0 <= y + dy < H + d and mask[y + dy][x + dx])
                           for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                out[y][x] = "o" if edge else "x"
    for y in range(H):
        for x in range(W):
            if g[y][x] != ".": out[y][x] = g[y][x]
    return out

G = dict(B, body=lambda f: cloud_body(f, tones=3, bias=-.05),
         colors={"o": "--o", "1": "--t1", "2": "--t2", "3": "--t3", "K": "--k"})
HS = dict(B, body=lambda f: cloud_body(f, tones=4, bands=True, thick=2),
         colors={"o": "--o", "1": "--t1", "2": "--t2", "3": "--t3", "4": "--t4", "K": "--k"})
I = dict(B, H=33, body=lambda f: extrude(cloud_body(f, tones=2, bias=.08)),
         colors={"o": "--o", "1": "--t1", "2": "--t2", "3": "--side", "x": "--side", "K": "--k"})

def frame(S, f="n", dy=0, arms=None, legs=False, tap=False):
    """arms: (left_pose, right_pose) or None. legs: feet planted on the bottom row."""
    W, H = S["W"], S["H"]
    g = blank(W, H)
    body = S["body"](f)
    bh = len(body)
    by = (H - bh - 1 + dy) if not legs else (H - bh - 6 + dy) if S is A else (H - bh - 7 + dy)
    if not legs: by = (H - bh) // 2 + dy
    paste(g, body, S["bx"], by)
    bottom = max(y for y in range(H) if any(c != "." for c in g[y]))
    if legs:
        hw = len(S["shoeL"][0])
        for i, lx in enumerate(S["legs_x"]):
            lift = 1 if (tap and i == 1) else 0
            shoe_top = H - 2 - lift
            line(g, lx, bottom + 1, lx, shoe_top - 1, S["limb"], S.get("legs_thick", 1))
            shoe = S["shoeL"] if i == 0 else S["shoeR"]
            paste(g, from_strings(shoe), lx + S["shoe_dx"][i], shoe_top)
    if arms:
        # shoulder row moves with squash/stretch: find it relative to body bottom
        srow = by + S["shoulder"] - (0 if f == "n" else (1 if f == "t" else -1))
        hand = S["hand"]; hh = len(hand) // 2
        for left, pose in ((True, arms[0]), (False, arms[1])):
            (ex, ey), (hx, hy) = S["poses"][pose]
            sxp = side(g, srow, left)
            m = 1 if left else -1
            line(g, sxp, srow, sxp + ex * m, srow + ey, S["limb"])
            paste(g, from_strings(hand), sxp + hx * m - hh, srow + hy - hh)
    return g

def sh(S, **kw): return shadows(frame(S, **kw), S["colors"])
def kf(name, frames):
    return "@keyframes " + name + " {\n" + "\n".join(f"  {p}% {{ box-shadow: {s}; }}" for p, s in frames) + "\n}"

# Each variant: (key, style, title, idle text, frames list of (pct, kwargs), duration)
V = [
  ("a-plain", A, "No limbs", "Floats and bobs one pixel.",
   [(0, {}), (50, dict(dy=-1))], 1.2),
  ("a-legs", A, "Legs only", "Stands and bounces on its legs, with a toe tap at the end of each loop.",
   [(0, dict(legs=True)), (25, dict(legs=True, dy=-1)), (50, dict(legs=True)), (75, dict(legs=True, tap=True))], 1.6),
  ("a-hands", A, "Hands only", "Hovers and waves hello with one hand.",
   [(0, dict(arms=("rest", "up"))), (25, dict(dy=-1, arms=("rest", "wave"))),
    (50, dict(arms=("rest", "up"))), (75, dict(dy=-1, arms=("rest", "wave")))], 1.2),
  ("a-both", A, "Hands + legs", "Breathes in, lifting its arms, and taps a foot.",
   [(0, dict(legs=True, arms=("rest", "rest"))), (25, dict(legs=True, dy=-1, arms=("lift", "lift"))),
    (50, dict(legs=True, arms=("rest", "rest"))), (75, dict(legs=True, tap=True, arms=("rest", "rest")))], 1.6),
  ("b-plain", B, "No limbs", "Breathes with squash and stretch.",
   [(0, {}), (25, dict(f="t")), (50, {}), (75, dict(f="s"))], 2.4),
  ("b-legs", B, "Legs only", "Squashes and stretches on planted feet, then taps a toe.",
   [(0, dict(legs=True)), (20, dict(legs=True, f="t")), (40, dict(legs=True)),
    (60, dict(legs=True, f="s")), (80, dict(legs=True, tap=True))], 2.4),
  ("b-hands", B, "Hands only", "Arms drift out on each breath, like treading water.",
   [(0, dict(arms=("rest", "rest"))), (25, dict(f="t", arms=("lift", "lift"))),
    (50, dict(arms=("rest", "rest"))), (75, dict(f="s", arms=("rest", "rest")))], 2.4),
  ("b-both", B, "Hands + legs", "Breathes, then gives a quick wave with a toe tap.",
   [(0, dict(legs=True, arms=("rest", "rest"))), (20, dict(legs=True, f="t", arms=("rest", "rest"))),
    (40, dict(legs=True, f="s", arms=("rest", "rest"))), (60, dict(legs=True, arms=("rest", "up"))),
    (70, dict(legs=True, arms=("rest", "wave"))), (80, dict(legs=True, tap=True, arms=("rest", "up"))),
    (90, dict(legs=True, arms=("rest", "rest")))], 2.8),
]

for prefix, S in (("e", E), ("f", F), ("g", G), ("h", HS), ("i", I)):
    for key, _, title, idle, frames, dur in [v for v in V if v[1] is B]:
        V.append((prefix + key[1:], S, title, idle, frames, dur))

V = [v for v in V if v[0][0] in "aefghi"]
css, cards = [], {k: [] for k in "aefghi"}
for key, S, title, idle, frames, dur in V:
    sh0 = sh(S, **frames[0][1])
    uniq = len({str(sorted(k.items())) for _, k in frames})
    css.append(f".{key} .sprite {{ box-shadow: {sh0}; animation: {key} {dur}s step-end infinite; }}\n"
               + kf(key, [(p, sh(S, **k)) for p, k in frames]))
    has_legs = frames[0][1].get("legs", False)
    cards[key[0]].append(f"""
      <article class="card {key}{' grounded' if has_legs else ''}">
        <div class="stage"><div class="actor" role="img" aria-label="Cloud character, {title.lower()}"><div class="sprite"></div></div></div>
        <div class="info">
          <h3>{title}</h3>
          <p>{idle}</p>
          <span class="meta">{uniq} frames · {dur}s loop</span>
        </div>
      </article>""")

if __name__ == "__main__":
    show(frame(A, legs=True, arms=("rest", "up")))
    show(frame(B, legs=True, arms=("rest", "wave")))
    show(frame(B, f="s", legs=True, tap=True, arms=("lift", "lift")))

ROWS = [
  ("a", "Puff", "8-bit · hand-placed · 3 colors"),
  ("e", "Marshmallow", "Flat pastel · no outline · 3 tones"),
  ("f", "Dusk", "Hue-shifted shading · selective outline"),
  ("g", "Sky", "New · cel-shaded blue · hard shadow"),
  ("h", "Sherbet", "New · color bands · thick outline"),
  ("i", "Cushion", "New · chunky 3D · extruded side"),
]
ROWS_HTML = "\n".join(f"""  <section class="style-row row-{k}">
    <div class="row-head"><h2>{n}</h2><span>{d}</span></div>
    <div class="grid">{''.join(cards[k])}
    </div>
  </section>""" for k, n, d in ROWS)

# ───────────── Marshmallow colorways ─────────────
MM = [  # name, light, mid, shade, mouth, limbs
  ("strawberry", "Strawberry", "#fde6ef", "#f8c8dc", "#efa2c4", "#b8406f", "#e57fac"),
  ("peach", "Peach", "#ffeadf", "#ffd0b8", "#f9ae8c", "#a14a2a", "#f29470"),
  ("lemon", "Lemon", "#fff6d6", "#ffe9a3", "#f7d36b", "#9a6a12", "#f2bf3f"),
  ("matcha", "Matcha", "#eef4dc", "#d6e6b0", "#b4cf80", "#4f6a1f", "#93b35a"),
  ("mint", "Mint", "#e3f7ee", "#bfead7", "#8fd6b8", "#2f7a5c", "#6cc39f"),
  ("babyblue", "Baby blue", "#e6f3ff", "#c4e2fb", "#94c6f2", "#2b5e9a", "#6aa8e6"),
  ("lavender", "Lavender", "#efe8ff", "#d9cbfb", "#bba5f2", "#5b3f9c", "#9f86e6"),
  ("cocoa", "Cocoa", "#f3e6dc", "#e2c8b4", "#c9a184", "#5a3622", "#a97a5a"),
]
def mm_vars(c): return f"--t1: {c[2]}; --t2: {c[3]}; --t3: {c[4]}; --k: {c[5]}; --limb: {c[6]}; --sw: {c[3]};"
MM_CSS = "\n".join(
    f".cw-{c[0]} {{ {mm_vars(c)} }}\n.row-e:has(#mm-{c[0]}:checked) .grid {{ {mm_vars(c)} }}" for c in MM)
MM_PICKER = '<fieldset class="swatches"><legend>Color</legend>' + "".join(
    f'<span class="sw"><input type="radio" name="mm" id="mm-{c[0]}"{" checked" if i == 0 else ""}>'
    f'<label for="mm-{c[0]}" class="cw-{c[0]}" title="{c[1]}"><span class="vh">{c[1]}</span></label></span>'
    for i, c in enumerate(MM)) + "</fieldset>"
MM_SECTION = f"""  <section class="style-row row-e">
    <div class="row-head"><h2>Marshmallow colorways</h2><span>8 flavors · same sprite, only the color variables change</span></div>
    <div class="grid">""" + "".join(f"""
      <article class="card e-both grounded cw-{c[0]}">
        <div class="stage"><div class="actor" role="img" aria-label="{c[1]} marshmallow cloud with hands and legs"><div class="sprite" style="animation-delay: -{i * .35:.2f}s"></div></div></div>
        <div class="info"><h3>{c[1]}</h3><span class="hex">{c[2]} · {c[3]} · {c[4]} · {c[5]}</span></div>
      </article>""" for i, c in enumerate(MM)) + """
    </div>
  </section>"""
ROWS_HTML = ROWS_HTML.replace('<div class="row-head"><h2>Marshmallow</h2><span>Flat pastel · no outline · 3 tones</span></div>',
    '<div class="row-head"><h2>Marshmallow</h2><span>Flat pastel · no outline · 3 tones</span>' + MM_PICKER + '</div>')
i = ROWS_HTML.index('  <section class="style-row row-f">')
ROWS_HTML = ROWS_HTML[:i] + MM_SECTION + "\n" + ROWS_HTML[i:]

PAGE = f"""<title>Cloud Crew</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Pixelify+Sans:wght@500;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap">
<style>
/* Layout: two rows of four, one row per body style, columns step through limb options left to right. Single dusk-arcade look, deliberately dark. */
:root {{
  color-scheme: dark;
  --bg: #17142a; --surface: #211c38; --line: #3a3360;
  --fg: #ece8f7; --muted: #a9a1c8; --accent: #e9b949;
  --font-display: "Pixelify Sans", "Courier New", monospace;
  --font-body: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;
  --font-code: "JetBrains Mono", ui-monospace, "SFMono-Regular", Menlo, monospace;
}}
* {{ box-sizing: border-box; }}
body {{ background: var(--bg); color: var(--fg); font: 400 16px/1.6 var(--font-body); }}
.wrap {{
  max-width: 1180px; margin: 0 auto; padding-block: 40px 72px;
  padding-left: max(16px, env(safe-area-inset-left, 0px));
  padding-right: max(16px, env(safe-area-inset-right, 0px));
  display: grid; gap: 44px;
}}
header {{ display: grid; gap: 10px; }}
.eyebrow {{ font: 500 12px/1 var(--font-code); letter-spacing: .12em; text-transform: uppercase; color: var(--accent); }}
h1, h2 {{ font-family: var(--font-display); font-weight: 700; margin: 0; line-height: 1.1; text-wrap: balance; }}
h1 {{ font-size: clamp(36px, 7vw, 60px); }}
h2 {{ font-size: 26px; }}
h3 {{ font: 700 20px/1.2 var(--font-display); margin: 0; }}
p {{ margin: 0; max-width: 65ch; }}
.lede {{ color: var(--muted); font-size: 18px; }}

.style-row {{ display: grid; gap: 16px; }}
.row-head {{ display: flex; flex-wrap: wrap; align-items: baseline; gap: 6px 14px; }}
.row-head span {{ font: 500 12px/1 var(--font-code); letter-spacing: .1em; text-transform: uppercase; color: var(--muted); }}
.grid {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; }}
.card {{ display: grid; grid-template-rows: auto 1fr; background: var(--surface); border: 2px solid var(--line); min-width: 0; }}
.stage {{ background: #fff !important; position: relative; height: 230px; overflow: hidden; display: grid; place-items: center; border-bottom: 2px solid var(--line); }}
.stage::after {{ display: none; content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 22px; background: var(--ground); box-shadow: inset 0 4px 0 var(--ground-top); }}
.grounded .stage {{ align-items: end; }}
.grounded .actor {{ margin-bottom: 22px; }}
.stage .actor {{ z-index: 1; }}
.actor {{ position: relative; font-size: var(--px); width: calc(var(--cw) * 1em); height: calc(var(--ch) * 1em); }}
.sprite {{ position: absolute; left: -1em; top: -1em; width: 1em; height: 1em; }}
.info {{ padding: 14px 16px 16px; display: grid; gap: 6px; align-content: start; }}
.info p {{ color: var(--muted); font-size: 15px; }}
.meta {{ font: 500 12px/1 var(--font-code); color: var(--accent); margin-top: 4px; font-variant-numeric: tabular-nums; }}

.row-a {{ --px: 7px; --cw: 28; --ch: 19; --k: #14121c; --w: #fcfcfc; --b: #9ad8f6;
  --ground: #2f8a3e; --ground-top: #5cc35a; }}
.row-a .stage {{ background: #3a9be0; }}
.row-b {{ --px: 5px; --cw: 48; --ch: 30;
  --o: #56649a; --t1: #ffffff; --t2: #eef1ff; --t3: #ccd4f2; --t4: #a2addb; --t5: #7d89c0; --k: #2a2448;
  --ground: #7a83b8; --ground-top: #9ea6d6; }}
.row-b .stage {{ background: linear-gradient(#f2b8a2 0 34%, #e9a7b3 34% 58%, #c9a9d6 58% 78%, #a7b9ea 78%); }}

.row-c {{ --px: 5px; --cw: 48; --ch: 30; --o: #0f380f; --k: #0f380f; --t1: #9bbc0f; --t2: #8bac0f; --t3: #306230;
  --ground: #0f380f; --ground-top: #306230; }}
.row-c .stage {{ background: #8bac0f; }}
.row-c .card .stage {{ border-bottom-color: #0f380f; }}
.row-d {{ --px: 5px; --cw: 48; --ch: 30; --o: #000; --k: #000; --t1: #fff; --t2: #000;
  --ground: repeating-conic-gradient(#000 0 25%, #fff 0 50%) 0 0 / 10px 10px; --ground-top: #000; }}
.row-d .stage {{ background: #fff; }}
.row-e {{ --px: 5px; --cw: 48; --ch: 30; --t1: #fde6ef; --t2: #f8c8dc; --t3: #efa2c4; --k: #b8406f; --limb: #e57fac;
  --ground: #9fdcc8; --ground-top: #bdeadb; }}
.row-e .stage {{ background: #cdeee3; }}
.row-f {{ --px: 5px; --cw: 48; --ch: 30; --o: #3d2f73; --o-lit: #a79be6; --k: #3d2f73;
  --t1: #fff6dc; --t2: #f1eefc; --t3: #cdd0f6; --t4: #9ea2e4; --t5: #7a6fc8;
  --ground: #1d3a4f; --ground-top: #2f5b70; }}
.row-f .stage {{ background: linear-gradient(#1f4560 0 40%, #2c5a73 40% 70%, #3d7086 70%); }}

.row-g {{ --px: 5px; --cw: 48; --ch: 30; --o: #1d3c78; --k: #1d3c78; --t1: #d8f0ff; --t2: #93cdf6; --t3: #5a9fe3; }}
.row-h {{ --px: 5px; --cw: 48; --ch: 30; --o: #5b3f8c; --k: #5b3f8c; --t1: #ffe4c4; --t2: #ffc8c8; --t3: #f4aed6; --t4: #c8a6f0; }}
.row-i {{ --px: 5px; --cw: 48; --ch: 33; --o: #33406b; --k: #33406b; --t1: #f4f7ff; --t2: #dde4f8; --side: #a9b6e3; }}

.swatches {{ border: 0; margin: 0 0 0 auto; padding: 0; display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }}
.swatches legend {{ float: left; margin-right: 6px; font: 500 12px/1 var(--font-code); letter-spacing: .1em; text-transform: uppercase; color: var(--muted); }}
.sw input {{ position: absolute; opacity: 0; pointer-events: none; }}
.sw label {{ display: block; width: 26px; height: 26px; cursor: pointer; background: var(--sw); border: 3px solid var(--line); box-shadow: inset 0 -6px 0 var(--t3); }}
.sw input:checked + label {{ border-color: var(--fg); }}
.sw input:focus-visible + label {{ outline: 3px solid var(--accent); outline-offset: 2px; }}
.vh {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}
.hex {{ font: 500 11px/1.4 var(--font-code); color: var(--muted); text-transform: uppercase; }}
{MM_CSS}

@media (max-width: 960px) {{ .grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
@media (max-width: 520px) {{
  .row-a {{ --px: 6px; }}
  .stage {{ height: 180px; }}
  .row-e, .row-f, .row-g, .row-h, .row-i {{ --px: 4px; }}
}}
@media (prefers-reduced-motion: reduce) {{ .sprite {{ animation-play-state: paused !important; }} }}
{chr(10).join(css)}
</style>

<main class="wrap">
  <header>
    <span class="eyebrow">Idle poses · pure CSS · no images, no JavaScript</span>
    <h1>Cloud Crew</h1>
    <p class="lede">One basic cloud with just a mouth, in six art styles. Puff, Marshmallow and Dusk are the keepers; Sky, Sherbet and Cushion are new. Each row steps through the limb options: none, legs only, hands only, then both.</p>
  </header>

{ROWS_HTML}
</main>
"""
if __name__ == "__main__":   # only when run directly: importing this file writes nothing
    open("index.html", "w").write(PAGE)
    open("cloud-crew-standalone.html", "w").write(
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        + PAGE.replace("<main", "</head>\n<body>\n<main", 1) + "\n</body>\n</html>\n")
