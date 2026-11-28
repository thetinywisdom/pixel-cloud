"""The tiny cloud (version A, max 16 px tall standing): every animation of the big cloud, drawn natively
at town size. Poses, timings and effects are read from the big cloud's definitions in ../anim.py;
this file only knows how to draw them small. Big-cloud distances are scaled down here.

    compose(**k)      front view (the big compose() keywords)
    compose_dir(**k)  any angle (the big compose_dir() keywords)
    pose(k)           either, like the big pose()
    walk_pose(theta, p)
"""
import contextlib, io, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
HOME = HERE if os.path.exists(os.path.join(HERE, "anim.py")) else os.path.dirname(HERE)   # where anim.py lives
sys.path.insert(0, HOME); _cwd = os.getcwd(); os.chdir(HOME)
with contextlib.redirect_stdout(io.StringIO()):
    import anim
os.chdir(_cwd)

TW, TH = 36, 28            # frame size; feet on the bottom row, centre line at column TW // 2
CX = TW // 2
K = 0.55                   # body scale (version A)
LEG = 4                    # leg rows below the body: 3 of leg + the shoe row
COLORS = anim.COLORS
SQ = {"n": (1.0, 1.0), "t": (0.97, 1.12), "s": (1.04, 0.9)}   # one pixel taller / shorter

def sdy(d):                # big-cloud pixels -> tiny pixels, never losing a 1 px move
    if not d: return 0
    v = round(d * K)
    return v if v else (1 if d > 0 else -1)
def sgn(v): return (v > 0) - (v < 0)

# ── body: the big cloud's ellipsoids, scaled and ray-cast at this size ──
_bcache = {}
def tbody(theta=0, sx=1.0, sy=1.0):
    key = (theta, sx, sy)
    if key in _bcache: return _bcache[key]
    th = math.radians(theta); c, s = math.cos(th), math.sin(th)
    pf = [(x * K * sx, (anim.GBASE - y) * K * sy, z * K * sx, a * K * sx, b * K * sy, cc * K * sx) for x, y, z, a, b, cc in anim.P3]
    top = max(y + b for _, y, _, _, b, _ in pf)
    H = math.ceil(top - 0.35)
    GW = 25; ax = GW // 2
    g = []
    for r in range(H):
        v = H - r - 0.5
        row = []
        for col in range(GW):
            u = col + 0.5 - ax - 0.5
            best = None
            for cx, cy, cz, a, b, cc in pf:
                A0, A1, A2 = u * c - cx, v - cy, u * s - cz
                D0, D2 = -s, c
                qa = (D0 / a) ** 2 + (D2 / cc) ** 2
                qb = 2 * (A0 * D0 / a ** 2 + A2 * D2 / cc ** 2)
                qc = (A0 / a) ** 2 + (A1 / b) ** 2 + (A2 / cc) ** 2 - 1
                disc = qb * qb - 4 * qa * qc
                if disc < 0: continue
                t = (-qb + math.sqrt(disc)) / (2 * qa)
                if best is None or t > best[0]:
                    Q0, Q2 = A0 + t * D0, A2 + t * D2
                    nx, ny, nz = Q0 / a ** 2, A1 / b ** 2, Q2 / cc ** 2
                    n = math.sqrt(nx * nx + ny * ny + nz * nz)
                    nx, ny, nz = nx / n, ny / n, nz / n
                    best = (t, (nx * c + nz * s, -ny, -nx * s + nz * c))
            if best is None: row.append("."); continue
            n = best[1]
            lam = sum(p * q for p, q in zip(n, anim.LIGHT)) * .5 + .5
            fall = r / max(1, H - 1)
            val = max(0, min(1, lam * .75 + (1 - fall) * .35 - .08))
            row.append(str(3 - int(round(val * 2))))
        g.append(row)
    while g and all(ch == "." for ch in g[0]): g.pop(0)
    _bcache[key] = (g, ax)
    return g, ax

# Smiles are 6 px wide like the big cloud's: a 4 px smile reads as two eyes over a mouth at this size.
MOUTHS = {"smile": ["K....K", ".KKKK."], "o": ["KK", "KK"], "grin": ["KKKKKK", ".KKKK."], "flat": [".KKKK."],
          "frown": [".KKKK.", "K....K"], "zig": ["K.K.", ".K.K"], "wavy": ["KK..", "..KK"], "laugh": ["KKKK", "K33K", ".KK."]}
MOUTHS34 = {"smile": ["K...K", ".KKK."], "o": ["K", "K"], "grin": ["KKKK", ".KK."], "flat": ["KKK"],
            "frown": [".KKK.", "K...K"], "zig": ["K.K", ".K."], "wavy": ["K..", ".KK"], "laugh": ["KKK", "K3K", ".K."]}
FRONT_Z = 8.6 * K

# ── mittens and gestures, drawn for the right hand (outward = right) ──
OPEN  = [".L.", "L2L", ".L."]
FIST  = ["LLL", "LLL"]
THUMB = ["L..", "L..", "LLL", "L2L", ".L."]      # thumb up over a round fist that narrows to the wrist
PEACE = ["L.L", "L.L", ".L.", "L2L", ".L."]
POINT = [".L...", "L2LLL", ".L..."]
GESTURES = [("Open", OPEN), ("Fist", FIST), ("Thumbs up", THUMB), ("Peace", PEACE), ("Point", POINT)]
# arm end (dx, dy) and the hand's top-left (dx, dy), from the shoulder pixel; True = in front of the body
POSES = {
    "rest":  ((0, 0), OPEN, (0, 1)),
    "lift":  ((2, 0), OPEN, (2, -1)),
    "up":    ((1, -3), OPEN, (0, -6)),
    "up2":   ((2, -3), OPEN, (2, -6)),
    "cheer": ((1, -3), FIST, (0, -5)),
    "thumb": ((1, -1), THUMB, (1, -6)),
    "peace": ((1, -1), PEACE, (1, -6)),
    "point": ((2, 0), POINT, (2, -1)),
    "shrug": ((2, -1), OPEN, (2, -4)),
    "hang":  ((0, 1), OPEN, (-1, 2)),
    "fist":  ((1, 1), FIST, (1, 1)),
    "reach": ((1, 1), OPEN, (1, 2)),
    "cheek": ((0, -1), OPEN, (-2, -3), True),
    "chin":  ((-2, 1), OPEN, (-6, -1), True),
    "head":  ((-3, -6), OPEN, (-6, -10), True),
}
SHOE_L, SHOE_R, HEEL = ["LL"], ["LL"], ["L"]

# ── symbols, props, rain and lightning at this size ──
FX = {
    "star": [".Y.", "YyY", ".Y."], "spark": [".Y.", "YyY", ".Y."], "spark_s": ["Y"],
    "heart": ["R.R", "RRR", ".R."], "heart_s": ["R.R", ".R."], "anger": ["R.R", "...", "R.R"], "anger_s": ["R.R"],
    "what": ["KK.", "..K", ".K.", "...", ".K."], "bang": ["K", "K", ".", "K"], "tear": ["D", "D"],
    "note": [".LL", ".L.", "LL."], "z": ["LL", ".L", "LL"], "Z": ["LLL", ".L.", "LLL"],
    "ha_l": ["L.", ".L"], "ha_r": [".L", "L."],
    "bolt": [".Y", "YY", "Y.", "YY", ".Y"],
}
# The pebble has a darker rim, so it shows on light ground.
PROPS = {"pebble": [".pp.", "pPPp", "pppp"], "star": [".Y.", "YyY", ".Y."], "apple": [".G", "RR", "RR"],
         "coin": ["YY", "Yy"], "flower": ["R.R", ".y.", ".G."]}
ITEM = None
ANCHOR = None
def place_item(g, ax, ay, over=True, layer=None):
    global ANCHOR
    ANCHOR = {"x": ax, "y": ay, "layer": layer or ("front" if over else "behind")}
    if ITEM is None: return
    rows = PROPS[ITEM]; w, h = len(rows[0]), len(rows); left = math.floor(ax - w / 2)
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            yy, xx = ay - h + j, left + i
            if ch != "." and 0 <= yy < TH and 0 <= xx < TW and (over or g[yy][xx] == "."): g[yy][xx] = ch

# ── drawing helpers ──
def blank(): return [["."] * TW for _ in range(TH)]
def put(g, rows, x, y, over=True):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != "." and 0 <= y + j < TH and 0 <= x + i < TW and (over or g[y + j][x + i] == "."): g[y + j][x + i] = ch
def line(g, x0, y0, x1, y1, ch, over=True):
    dx, dy = abs(x1 - x0), -abs(y1 - y0); sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1); err = dx + dy
    while True:
        if 0 <= y0 < TH and 0 <= x0 < TW and (over or g[y0][x0] == "."): g[y0][x0] = ch
        if x0 == x1 and y0 == y1: break
        e2 = 2 * err
        if e2 >= dy: err += dy; x0 += sx
        if e2 <= dx: err += dx; y0 += sy
def mirror(rows): return [r[::-1] for r in rows]

def paste_body(g, theta, f, mouth, by, shift=0):
    sx, sy = SQ[f]
    b, ax = tbody(theta, sx, sy)
    b = [row[:] for row in b]
    th = math.radians(theta)
    if math.cos(th) > .3:
        m = MOUTHS[mouth] if abs(math.sin(th)) <= .3 else MOUTHS34[mouth]
        my = int(len(b) * 0.58) - 1 - (1 if len(m) > 2 else 0)
        mx = round(ax + FRONT_Z * sx * math.sin(th) - len(m[0]) / 2)
        for j, row in enumerate(m):
            for i, ch in enumerate(row):
                if ch != "." and 0 <= my + j < len(b) and 0 <= mx + i < len(b[0]): b[my + j][mx + i] = ch
    ox = CX - ax + shift
    for r, row in enumerate(b):
        for c, ch in enumerate(row):
            if ch != "." and 0 <= by + r < TH: g[by + r][ox + c] = ch
    return len(b)

def body_top(f):
    return TH - LEG - len(tbody(0, *SQ[f])[0])

def finish(g, dark, rain, bolt, bottom, fx):
    if dark:
        tr = anim.DARK_MAP[dark]
        for y in range(TH):
            for x in range(TW):
                g[y][x] = g[y][x].translate(tr)
                if dark >= 2 and g[y][x] == "K": g[y][x] = "k"
    xs = [x for x in range(TW) if g[bottom][x] in "123abcdefghi"]
    if rain is not None and xs:
        fr, gap = rain if isinstance(rain, tuple) else (rain, 3)
        gap = 2 if gap <= 3 else 3
        for n, x in enumerate(range(min(xs) + 1, max(xs), gap)):
            span = TH - 1 - bottom
            y = bottom + 1 + (anim.RAIN_PHASE[n % 8] + fr) % max(1, span)
            if y < TH and g[y][x] == ".": g[y][x] = "D"
    if bolt and xs:
        rows = FX["bolt"] if bolt == "l" else mirror(FX["bolt"])
        put(g, rows, min(xs) if bolt == "l" else max(xs) - 1, bottom + 1)
    for name, x, y in fx:                  # big-cloud positions, mapped by the symbol's centre and bottom
        big = anim.FX[name]; bw, bh = len(big[0]), len(big)
        cx, base = x + bw / 2, y + bh
        rows = FX[name]; w, h = len(rows[0]), len(rows)
        tx = round(CX + (cx - 30) * K - w / 2); ty = round(TH - (anim.H - base) * K) - h
        put(g, rows, tx, max(0, ty))

# ── front view ──
def compose(f="n", dy=0, legs=("down", "down"), hands=("rest", "rest"), mouth="smile",
            lean=0, prop=None, fx=(), dark=0, rain=None, bolt=None):
    g = blank()
    shift = sgn(lean)
    by = body_top(f) + sdy(dy)
    bh = paste_body(g, 0, f, mouth, by, shift)
    bottom = by + bh - 1
    if prop == "head":
        top = min(y for y in range(TH) for x in range(CX - 1 + shift, CX + 2 + shift) if g[y][x] != ".")
        place_item(g, CX + .5 + shift, top + 1)
    for i, lx in enumerate((CX - 3, CX + 3)):
        st = legs[i]; out = -1 if i == 0 else 1
        if st == "sit":                     # feet out toward you: just the soles under the body's edge
            put(g, ["LL", "LL"], lx + (out if out > 0 else -2) - (0 if out > 0 else -1) + shift, TH - 2)
            continue
        foot = TH - 1 if st == "down" else bottom + 3 if st == "air" else TH - 1 - max(1, round(int(st) * 0.5))
        foot = max(foot, bottom + 2)
        line(g, lx + shift, bottom + 1, lx, foot - 1, "L")
        put(g, ["LL"], lx if out > 0 else lx - 1, foot)
    srow = by + round(bh * 0.55)
    for right, pose in ((False, hands[0]), (True, hands[1])):
        xs = [x for x in range(TW) if g[srow][x] in "123"]
        sx = (max(xs) + 1) if right else (min(xs) - 1)
        (ex, ey), st, (px, py), *front = POSES[pose]
        o = 1 if right else -1
        line(g, sx, srow, sx + ex * o, srow + ey, "L")
        w = len(st[0])
        if right: put(g, st, sx + px, srow + py)
        else: put(g, mirror(st), sx - px - w + 1, srow + py)
        if right and prop == "hand":
            place_item(g, sx + px + w / 2, srow + py)
    finish(g, dark, rain, bolt, bottom, fx)
    if prop == "ground": place_item(g, CX + .5, TH, over=False)
    return g

# ── any angle ──
def compose_dir(theta, f="n", mouth="smile", dy=0,
                legs=((-4.5, 0, 0), (4.5, 0, 0)), arms=((-14.5, 0, 0), (14.5, 0, 0)), ground=None, carry=None, head=False):
    g = blank()
    th = math.radians(theta); c, s = math.cos(th), math.sin(th)
    by = body_top(f) + sdy(dy)
    bh = len(tbody(theta, *SQ[f])[0])
    bottom = by + bh - 1
    for x, z, lift in sorted(legs, key=lambda l: -l[0] * s + l[1] * c):
        xt, zt = x * 0.67, z * 0.2           # a short stride: at 3/4 the legs keep an even gap (4 to 6 px)
        lx = CX + math.floor(xt * c + zt * s + 0.5)   # same columns as the standing legs when facing you
        foot = TH - 1 - (max(1, round(lift * 0.5)) if lift else 0)
        line(g, lx, bottom + 1, lx, foot - 1, "L")
        if s > .35: put(g, ["LL"], lx, foot)
        elif s < -.35: put(g, ["LL"], lx - 1, foot)
        elif c < 0: put(g, HEEL, lx, foot)
        else: put(g, ["LL"], lx - 1 if lx < CX else lx, foot)
    srow = by + round(bh * 0.55)
    parts = []
    for x, z, hdy, *shift in arms:
        xs_ = x * K
        hx = xs_ + (3 if x > 0 else -3) + (shift[0] * 0.5 if shift else 0)
        sh = (round(CX - 0.5 + xs_ * c), srow)
        hand = (round(CX - 0.5 + hx * c + z * 0.5 * s), srow + 2 + round(hdy * 0.5))
        parts.append((-x * s + z * c, x, sh, hand))
    def draw_arm(x, sh, hand, over):
        (x0, y0), (x1, y1) = sh, hand
        line(g, x0, y0, x1, y1 - 1, "L", over)
        put(g, OPEN if x > 0 else mirror(OPEN), x1 - 1, y1 - 1, over)
        if carry and x > 0: place_item(g, x1 + .5, y1 - 1, over)
    for d, x, sh, hand in sorted(parts):
        if d < -.5: draw_arm(x, sh, hand, False)
    paste_body(g, theta, f, mouth, by)
    for d, x, sh, hand in sorted(parts):
        if d >= -.5: draw_arm(x, sh, hand, True)
    if head:
        top = min(y for y in range(TH) for x in range(CX - 1, CX + 2) if g[y][x] != ".")
        place_item(g, CX + .5, top + 1)
    if ground: place_item(g, CX + .5, TH, over=False)
    return g

def compose_turn(theta, f="n", mouth="smile", head=False): return compose_dir(theta, f, mouth, head=head)

def walk_pose(theta, p, head=False):
    Z, A = anim.STRIDE, anim.SWING
    if p == 0: legs, arms, dy = ((-4.5, Z, 0), (4.5, -Z, 0)), ((-14.5, -A, 0), (14.5, A, -1)), 0
    elif p == 1: legs, arms, dy = ((-4.5, 0, 0), (4.5, 0, 2)), ((-14.5, 0, 0), (14.5, 0, 0)), -1
    elif p == 2: legs, arms, dy = ((-4.5, -Z, 0), (4.5, Z, 0)), ((-14.5, A, -1), (14.5, -A, 0)), 0
    else: legs, arms, dy = ((-4.5, 0, 2), (4.5, 0, 0)), ((-14.5, 0, 0), (14.5, 0, 0)), -1
    return compose_dir(theta, dy=dy, legs=legs, arms=arms, head=head)

def pose(k):
    global ANCHOR
    ANCHOR = None
    return compose_dir(**k) if "theta" in k else compose(**k)
def anchor_of(k):
    pose(k); return dict(ANCHOR) if ANCHOR else None

def show(g): print("\n".join("".join(r) for r in g)); print()

# ── the same names the big cloud exports, so export.py can package either size ──
W, H = TW, TH
from anim import (ANIMS, EMOTES, EXPRESSIONS, ALL_ANIMS, PICKUP, FULL_STEPS, VIEWS, FX_COLORS, STORM, DARK_STEPS,
                  DARK_VARS_CSS, WALK_DUR, timeline, item_css, kf, shadows)
def item_shadow(name):
    rows = PROPS[name]; w, h = len(rows[0]), len(rows)
    left = w // 2 if w % 2 == 0 else (w + 1) // 2
    return ", ".join(f"{i - left + 1}em {j - h + 1}em var({COLORS[ch]})"
                     for j, row in enumerate(rows) for i, ch in enumerate(row) if ch != ".")

if __name__ == "__main__":
    show(compose()); show(compose_dir(45)); show(compose_dir(90)); show(compose_dir(180))
    show(compose(hands=("cheer", "thumb"), mouth="grin"))
