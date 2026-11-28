"""Preview page for the tiny cloud: every animation, the turnaround, the 8-way walk and the pick-up with any item.
Run: python3 tinypage.py   (writes index.html)"""
import math
import tinyanim as T
A = T.anim
from build import MM

def mm_vars(c): return f"--t1: {c[2]}; --t2: {c[3]}; --t3: {c[4]}; --k: {c[5]}; --limb: {c[6]};"
BB = next(c for c in MM if c[0] == "babyblue")
order = sorted(MM, key=lambda c: c[0] != "babyblue")
sh = lambda g: T.shadows(g, T.COLORS)
css, n = [], [0]
def anim_css(cls, frames_pct, dur, item=None):
    """frames_pct: [(percent, grid)]; item: [(percent, anchor)] for the item overlay."""
    css.append(f".{cls} .sprite {{ box-shadow: {frames_pct[0][1]}; animation: {cls} {dur}s step-end infinite; }}\n" + T.kf(cls, frames_pct))
    if item:
        css.append(f".{cls} .item {{ {T.item_css(item[0][1])} animation: {cls}-it {dur}s step-end infinite; }}\n@keyframes {cls}-it {{\n"
                   + "\n".join(f"  {p}% {{ {T.item_css(a)} }}" for p, a in item) + "\n}")
def card(cls, title, meta, desc="", item=False):
    return f"""<article class="card {cls}"><div class="stage"><div class="actor" role="img" aria-label="{title}"><div class="sprite"></div>{'<div class="item"></div>' if item else ''}</div></div>
      <div class="info"><div class="name-row"><h3>{title}</h3><span class="meta">{meta}</span></div>{f'<p>{desc}</p>' if desc else ''}</div></article>"""

# turnaround
turn = [(i * 12.5, sh(T.compose_turn(t))) for i, (t, _) in enumerate(A.VIEWS)]
anim_css("t-turn", turn, 2.4)
views = []
for i, (t, name) in enumerate(A.VIEWS):
    css.append(f".v-{i} .sprite {{ box-shadow: {turn[i][1]}; }}")
    views.append(f'<figure class="view v-{i}"><div class="vstage"><div class="actor" role="img" aria-label="{name} view"><div class="sprite"></div></div></div><figcaption><b>{name}</b> · {t}°</figcaption></figure>')
# walk pad
NAMES = dict(A.VIEWS)
for t, _ in A.VIEWS: anim_css(f"t-walk-{t}", [(p * 25, sh(T.walk_pose(t, p))) for p in range(4)], A.WALK_DUR)
PAD = [(225, "↖"), (180, "↑"), (135, "↗"), (270, "←"), (None, ""), (90, "→"), (315, "↙"), (0, "↓"), (45, "↘")]
pad = "".join('<div class="pad-center"><span>8-way</span>walk</div>' if t is None else
              f'<figure class="pad-tile t-walk-{t}"><div class="vstage"><div class="actor" role="img" aria-label="Walking {NAMES[t]}"><div class="sprite"></div></div></div><figcaption><b>{a}</b> {NAMES[t]}</figcaption></figure>'
              for t, a in PAD)
# groups
groups = {}
for gname, items in (("basics", A.ANIMS), ("emotes", A.EMOTES), ("expressions", A.EXPRESSIONS), ("pickup", A.PICKUP)):
    cards = groups[gname] = []
    for key, title, desc, dur, frames in items:
        fr = [(p, sh(T.pose(k))) for p, k in frames]
        it = [(p, T.anchor_of(k)) for p, k in frames] if gname == "pickup" else None
        anim_css(f"t-{key}", fr, dur, it)
        cards.append(card(f"t-{key}", title, f"{len({s for _, s in fr})} frames · {dur}s", desc, item=bool(it)))
# full pick-up story
fd, ff = A.timeline(A.FULL_STEPS)
anim_css("t-full", [(p, sh(T.pose(k))) for p, k in ff], fd, [(p, T.anchor_of(k)) for p, k in ff])
# actual size strip
idle = [(p, sh(T.pose(k))) for p, k in A.ANIMS[0][4]]
ITEMS = list(T.PROPS)
ITEM_CSS = "\n".join(f"body:has(#it-{n}:checked) .item {{ --odd: {len(T.PROPS[n][0]) % 2}; }}\n"
                     f"body:has(#it-{n}:checked) .item::before {{ box-shadow: {T.item_shadow(n)}; }}" for n in ITEMS)
ITEM_PICK = '<fieldset class="pills"><legend>Item</legend>' + "".join(
    f'<input type="radio" name="it" id="it-{n}"{" checked" if i == 0 else ""}><label for="it-{n}">{n.capitalize()}</label>' for i, n in enumerate(ITEMS)) + "</fieldset>"
SW = "".join(f'<span class="sw"><input type="radio" name="mm" id="mm-{c[0]}"{" checked" if c[0] == "babyblue" else ""}>'
             f'<label for="mm-{c[0]}" class="sw-{c[0]}" title="{c[1]}"><span class="vh">{c[1]}</span></label></span>' for c in order)
CW = "\n".join(f"body:has(#mm-{c[0]}:checked) main {{ {mm_vars(c)} }}\n.sw-{c[0]} {{ {mm_vars(c)} }}" for c in MM)

PAGE = f"""<title>Cloud Crew Tiny</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Pixelify+Sans:wght@500;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap">
<style>
/* Layout: control bar, the actual-size strip, then turnaround, walk, pick-up and the animation sheets. Single dusk-arcade look, deliberately dark; stages are white. */
:root {{
  color-scheme: dark;
  --bg: #17142a; --surface: #211c38; --line: #3a3360;
  --fg: #ece8f7; --muted: #a9a1c8; --accent: #e9b949; --gravel: #cfc8b6;
  --font-display: "Pixelify Sans", "Courier New", monospace;
  --font-body: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;
  --font-code: "JetBrains Mono", ui-monospace, "SFMono-Regular", Menlo, monospace;
  {mm_vars(BB)}
  {" ".join(f"{k}: {v};" for k, v in A.FX_COLORS.items())}
  --px: 5px;
}}
* {{ box-sizing: border-box; }}
body {{ background: var(--bg); color: var(--fg); font: 400 16px/1.6 var(--font-body); }}
.wrap {{ max-width: 1180px; margin: 0 auto; padding-block: 40px 72px;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px));
  display: grid; gap: 36px; }}
header {{ display: grid; gap: 10px; }}
.eyebrow {{ font: 500 12px/1 var(--font-code); letter-spacing: .12em; text-transform: uppercase; color: var(--accent); }}
h1 {{ font: 700 clamp(36px, 7vw, 60px)/1.1 var(--font-display); margin: 0; }}
h2 {{ font: 700 26px/1.1 var(--font-display); margin: 0; }}
h3 {{ font: 700 19px/1.2 var(--font-display); margin: 0; }}
p {{ margin: 0; max-width: 65ch; }}
.lede {{ color: var(--muted); font-size: 18px; }}
section {{ display: grid; gap: 14px; }}
.controls {{ display: flex; flex-wrap: wrap; gap: 14px 32px; padding: 14px 16px; background: var(--surface); border: 2px solid var(--line); }}
fieldset {{ border: 0; margin: 0; padding: 0; display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }}
legend {{ float: left; margin-right: 8px; font: 500 12px/1 var(--font-code); letter-spacing: .1em; text-transform: uppercase; color: var(--muted); }}
.sw input, .pills input {{ position: absolute; opacity: 0; pointer-events: none; }}
.sw label {{ display: block; width: 28px; height: 28px; cursor: pointer; background: var(--t2); border: 3px solid var(--line); box-shadow: inset 0 -7px 0 var(--t3); }}
.sw input:checked + label {{ border-color: var(--fg); }}
.pills label {{ cursor: pointer; font: 500 14px/1 var(--font-display); padding: 7px 11px; border: 2px solid var(--line); background: var(--bg); color: var(--fg); }}
.pills input:checked + label {{ background: var(--accent); color: #17142a; border-color: var(--accent); }}
.sw input:focus-visible + label, .pills input:focus-visible + label {{ outline: 3px solid var(--accent); outline-offset: 2px; }}
.vh {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}
.actor {{ {T.anim.DARK_VARS_CSS} position: relative; font-size: var(--px); width: {T.W}em; height: {T.H}em; }}
.sprite {{ position: absolute; left: -1em; top: -1em; width: 1em; height: 1em; z-index: 1; }}
.item {{ position: absolute; left: 0; top: 0; width: 0; height: 0; --odd: 0; }}
.item::before {{ content: ""; position: absolute; left: -1em; top: -1em; width: 1em; height: 1em; box-shadow: {T.item_shadow(ITEMS[0])}; }}
.sizes {{ justify-self: start; display: flex; flex-wrap: wrap; align-items: flex-end; gap: 28px; padding: 18px 20px 14px; background: var(--gravel); border: 2px solid var(--line); }}
.sizes figure {{ margin: 0; display: grid; justify-items: center; gap: 8px; }}
.sizes .actor {{ font-size: var(--z); }}
.sizes figcaption {{ font: 500 12px/1 var(--font-code); color: #4a4560; }}
.ruler {{ width: 3px; background: repeating-linear-gradient(#4a4560 0 3px, transparent 3px 6px); height: calc(16 * 4px); align-self: end; margin-bottom: 26px; position: relative; }}
.grid {{ display: grid; grid-template-columns: repeat(var(--cols, 3), minmax(0, 1fr)); gap: 14px; }}
.card {{ display: grid; grid-template-rows: auto 1fr; background: var(--surface); border: 2px solid var(--line); min-width: 0; }}
.stage {{ background: #fff; height: 170px; display: grid; place-items: center; overflow: hidden; border-bottom: 2px solid var(--line); }}
.info {{ padding: 12px 14px 14px; display: grid; gap: 4px; align-content: start; }}
.info p {{ color: var(--muted); font-size: 14px; }}
.name-row {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 4px 10px; }}
.meta {{ font: 500 12px/1 var(--font-code); color: var(--accent); font-variant-numeric: tabular-nums; }}
.split {{ display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 7fr); gap: 14px; align-items: stretch; }}
.big-stage {{ position: relative; background: #fff; border: 2px solid var(--line); min-height: 300px; display: grid; place-items: center; overflow: hidden; }}
.big-stage .actor {{ --px: 8px; }}
.note {{ position: absolute; left: 10px; bottom: 8px; font: 500 12px/1.3 var(--font-code); color: #8a86a6; }}
.views, .pad {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; }}
.pad {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }}
figure.view, figure.pad-tile {{ margin: 0; display: grid; gap: 4px; }}
.vstage {{ background: #fff; border: 2px solid var(--line); height: 110px; display: grid; place-items: center; overflow: hidden; }}
.vstage .actor {{ --px: 3px; }}
figure.view figcaption, figure.pad-tile figcaption {{ font: 400 12px/1.3 var(--font-code); color: var(--muted); text-align: center; }}
figcaption b {{ color: var(--fg); font-weight: 500; }}
.pad-center {{ display: grid; place-content: center; text-align: center; font: 700 18px/1.2 var(--font-display); border: 2px dashed var(--line); }}
.pad-center span {{ display: block; font: 500 11px/1.4 var(--font-code); letter-spacing: .1em; text-transform: uppercase; color: var(--accent); }}
.sec-head {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px 20px; }}
@media (max-width: 960px) {{ .split {{ grid-template-columns: 1fr; }} .grid {{ --cols: 2 !important; }} }}
@media (max-width: 560px) {{ .grid {{ --cols: 1 !important; }} .views {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} .big-stage .actor {{ --px: 6px; }} }}
@media (prefers-reduced-motion: reduce) {{ .sprite, .item {{ animation-play-state: paused !important; }} }}
{CW}
{ITEM_CSS}
.sizes .sprite {{ box-shadow: {idle[0][1]}; animation: t-idle 2.4s step-end infinite; }}
{chr(10).join(css)}
</style>

<main class="wrap">
  <header>
    <span class="eyebrow">Marshmallow · tiny version · pure CSS</span>
    <h1>Cloud Crew Tiny</h1>
    <p class="lede">The town-sized cloud: 15 px tall standing and 16 px at most, next to people of about 5 × 15 px. Every animation of the normal cloud, drawn natively at this size. Mouth only, baby blue by default.</p>
  </header>

  <div class="controls"><fieldset><legend>Color</legend>{SW}</fieldset>{ITEM_PICK}</div>

  <section aria-labelledby="sizeh"><h2 id="sizeh">Actual size</h2>
    <div class="sizes">
      <figure><div class="actor" style="--z: 1px" role="img" aria-label="Tiny cloud at actual size"><div class="sprite"></div></div><figcaption>1×</figcaption></figure>
      <figure><div class="actor" style="--z: 2px" role="img" aria-label="Tiny cloud at 2x"><div class="sprite"></div></div><figcaption>2×</figcaption></figure>
      <figure><div class="actor" style="--z: 4px" role="img" aria-label="Tiny cloud at 4x"><div class="sprite"></div></div><figcaption>4× · 16 px ruler</figcaption></figure>
      <div class="ruler" aria-hidden="true"></div>
    </div>
  </section>

  <section aria-labelledby="turnh"><h2 id="turnh">Turnaround</h2>
    <div class="split"><div class="big-stage t-turn"><div class="actor" role="img" aria-label="Turning a full circle"><div class="sprite"></div></div><span class="note">8 views · 2.4s</span></div>
      <div class="views">{''.join(views)}</div></div>
  </section>

  <section aria-labelledby="walkh"><h2 id="walkh">Walk in 8 directions</h2>
    <div class="pad" style="max-width: 640px">{pad}</div>
  </section>

  <section aria-labelledby="pickh"><h2 id="pickh">Pick up, show, keep</h2>
    <p class="lede">Any item: the frames hold no item, only where it goes. Pick one in the bar above.</p>
    <div class="split"><div class="big-stage t-full"><div class="actor" role="img" aria-label="The full pick-up sequence"><div class="sprite"></div><div class="item"></div></div><span class="note">Full sequence · {fd:.1f}s</span></div>
      <div class="grid" style="--cols: 2">{''.join(groups['pickup'])}</div></div>
  </section>

  <section aria-labelledby="bash"><h2 id="bash">Basics</h2><div class="grid" style="--cols: 3">{''.join(groups['basics'])}</div></section>
  <section aria-labelledby="emoh"><h2 id="emoh">Gestures and emotes</h2><div class="grid" style="--cols: 4">{''.join(groups['emotes'])}</div></section>
  <section aria-labelledby="exph"><h2 id="exph">Expressions</h2><div class="grid" style="--cols: 4">{''.join(groups['expressions'])}</div></section>
</main>
"""
PAGE = PAGE.replace('<section aria-labelledby="bash">', '<section aria-labelledby="bash">', 1)
open("index.html", "w").write(PAGE)
open("tiny-standalone.html", "w").write('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
                                         + PAGE.replace("<main", "</head>\n<body>\n<main", 1) + "\n</body>\n</html>\n")
print("ok", len(PAGE))
