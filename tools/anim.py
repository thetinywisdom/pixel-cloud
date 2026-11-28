"""Marshmallow cloud with round mittens: hand gestures + basic animations.
Run: python3 anim.py   (writes index.html and anim-standalone.html)"""
import contextlib, io, math
with contextlib.redirect_stdout(io.StringIO()):
    from build import MM, NP, paste, line, side, mirror, from_strings, shadows, blank
from engine import blob, stamp, show

W, H, BX = 60, 38, 13
COLORS = {"1": "--t1", "2": "--t2", "3": "--t3", "K": "--k", "L": "--limb",
          "Y": "--gold", "y": "--gold-hi", "R": "--red", "D": "--drop"}
STORM, DARK_STEPS = "#323a52", (25, 50, 72)   # % of storm color mixed in at dark levels 1-3
for _lvl, _chars in enumerate(("abc", "def", "ghi")):
    for _t, _ch in enumerate(_chars):
        COLORS[_ch] = f"--t{_t + 1}{'abc'[_lvl]}"
COLORS["k"] = "--t1"
DARK_MAP = [None] + [str.maketrans("123", chars) for chars in ("abc", "def", "ghi")]
DARK_VARS_CSS = " ".join(
    f"--t{t}{'abc'[l]}: color-mix(in srgb, var(--t{t}), {STORM} {DARK_STEPS[l]}%);" for l in range(3) for t in (1, 2, 3))
FX_COLORS = {"--gold": "#f2b632", "--gold-hi": "#ffe58a", "--red": "#e8546a", "--drop": "#58a6ea",
             "--pebble": "#a29b92", "--pebble-dk": "#6f6962"}
FX_COLORS["--leaf"] = "#5fb36a"
COLORS.update({"P": "--pebble", "p": "--pebble-dk", "G": "--leaf"})
# Sample things the cloud can pick up. The animation itself is item-free: every frame records an
# anchor (where the item's bottom-center sits, and whether it is in front of or behind the cloud).
PROPS = {
    "pebble": [".PP.", "PPPp", "pppp"],
    "star":   ["..Y..", ".YyY.", "YYyYY", ".YYY.", ".Y.Y."],
    "apple":  ["..pG.", ".RpR.", "RRRRR", "RRRRR", ".RRR."],
    "coin":   [".YYY.", "YyyYY", "YyYYY", "YYYYY", ".YYY."],
    "flower": [".R.R.", "RRyRR", ".RyR.", "..G..", ".GG..", "..G.."],
}
ITEM = None      # name in PROPS to draw the item into the frames; None leaves the frames item-free
ANCHOR = None    # set by the last composed frame: {"x", "y", "layer"} or None when no item is visible

def place_item(g, ax, ay, over=True, layer=None):
    """Records the item anchor (ax = center, ay = the row just below the item) and, if ITEM is set,
    draws that item there. over=False draws only where the cloud has no pixel (item is behind it)."""
    global ANCHOR
    ANCHOR = {"x": ax, "y": ay, "layer": layer or ("front" if over else "behind")}
    if ITEM is None: return
    rows = PROPS[ITEM]; w, h = len(rows[0]), len(rows)
    left = math.floor(ax - w / 2)
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            yy, xx = ay - h + j, left + i
            if ch != "." and 0 <= yy < len(g) and 0 <= xx < len(g[0]) and (over or g[yy][xx] == "."):
                g[yy][xx] = ch
SQ = {"n": (1, 1), "t": (.95, 1.07), "s": (1.06, .88)}

# ── mouths (body-relative position before squash) ──
MOUTHS = {
    "smile": (["K....K", ".KKKK."], (14, 13)),
    "o":     ([".KK.", "K33K", ".KK."], (15, 12)),
    "grin":  (["KKKKKK", "K3333K", ".KKKK."], (14, 12)),
    "flat":  ([".KKKK."], (14, 14)),
    "frown": ([".KKKK.", "K....K"], (14, 13)),
    "zig":   (["K.K.K.K", ".K.K.K."], (14, 13)),
    "wavy":  ([".KK..K", "K..KK."], (14, 13)),
    "laugh": (["KKKKKK", "K3333K", "K3333K", ".KKKK."], (14, 11)),
}
# ── emote symbols and props, placed by canvas position ──
FX = {
    "star":    ["..Y..", ".YyY.", "YYyYY", ".YYY.", ".Y.Y."],
    "spark":   ["..Y..", "..Y..", "YYyYY", "..Y..", "..Y.."],
    "spark_s": [".Y.", "YyY", ".Y."],
    "heart":   [".RR.RR.", "RRRRRRR", "RRRRRRR", ".RRRRR.", "..RRR..", "...R..."],
    "heart_s": [".R.R.", "RRRRR", ".RRR.", "..R.."],
    "anger":   [".R.R.", "RR.RR", ".....", "RR.RR", ".R.R."],
    "anger_s": ["R.R", "...", "R.R"],
    "what":    [".KKK.", "K...K", "....K", "..KK.", "..K..", ".....", "..K.."],
    "bang":    ["KK", "KK", "KK", "KK", "..", "KK"],
    "tear":    [".D.", ".D.", "DDD", "DDD", ".D."],
    "note":    ["..LL.", "..L.L", "..L..", "..L..", "LLL..", "LLL.."],
    "z":       ["LLL", ".L.", "LLL"],
    "Z":       ["LLLL", "..L.", ".L..", "LLLL"],
    "ha_l":    ["L..", ".L.", "..L"],
    "ha_r":    ["..L", ".L.", "L.."],
    "bolt":    ["...YY", "..YY.", ".YY..", ".YYYY", "...Yy", "..YY.", ".YY..", ".Y...", "Y...."],
}
RAIN_PHASE = [0, 5, 2, 7, 3, 6, 1, 4]
# ── mitten gestures, drawn for the right hand (outward = right) ──
OPEN  = ["..LLL..", ".L222L.", "L22222L", "L22223L", "L22233L", ".L333L.", "..LLL.."]
FIST  = ["..LLLL.", ".L2222L", "LL2222L", "L22222L", "LL2223L", ".L3333L", "..LLLL."]   # round mitten fist, thumb nub on the inner side
THUMB = ["..LL....", ".L22L...", ".L22L...", "LL22LLLL", "L222222L", "L22222LL", "L222222L",
         "L22223LL", "L222333L", ".LLLLLL."]
PEACE = [".LL...LL.", "L22L.L22L", "L22L.L22L", ".L22L22L.", ".L22222L.", "L2222223L",
         "L222222LL", "L2222233L", ".L33333L.", "..LLLLL.."]
POINT = [".LLLLL......", "L22222LLLLL.", "L2222222222L", "L22222LLLLL.", "L22222L.....",
         "L2222LL.....", "L22233L.....", ".LLLLL......"]
GESTURES = [("Open", OPEN), ("Fist", FIST), ("Thumbs up", THUMB), ("Peace", PEACE), ("Point", POINT)]

POSES = {  # arm end (dx, dy), hand stamp, stamp offset (dx, dy) from the shoulder
    "rest":  ((3, 3), OPEN, (2, 3)),
    "lift":  ((3, 1), OPEN, (3, -2)),
    "up":    ((2, -3), OPEN, (0, -9)),
    "up2":   ((4, -3), OPEN, (3, -9)),
    "cheer": ((2, -3), FIST, (0, -9)),
    "thumb": ((3, -1), THUMB, (1, -10)),
    "peace": ((3, -1), PEACE, (1, -10)),
    "point": ((3, 0), POINT, (2, -2)),
    "shrug": ((3, -1), OPEN, (3, -5)),
    "hang":  ((1, 3), OPEN, (0, 4)),          # limp, close to the body
    "fist":  ((3, 2), FIST, (3, 3)),          # clenched at the sides
    "reach": ((3, 3), OPEN, (3, 3)),          # down to the ground while squatting
    "cheek": ((-2, 0), OPEN, (-8, -3), True), # on the cheek (arm drawn over the body)
    "chin":  ((-5, 2), OPEN, (-11, 0), True), # thinking, under the mouth
    "head":  ((-8, -11), OPEN, (-12, -17), True),  # reaching over to the top of the head
}
SOLE = [".LL.", "LLLL", ".LL."]
SHOE_L, SHOE_R = [".LLL", "LLLL"], ["LLL.", "LLLL"]
HEEL = [".LL.", "LLLL"]

import math
# The body as ellipsoids in 3D: (x, y, z, rx, ry, rz). x is measured from the
# cloud's vertical axis, y down from the top of the grid, z toward the viewer.
P3 = [
    (0, 17, 0, 14, 4.5, 8),      # wide flat base
    (-7.5, 13, 1, 6, 6, 6), (-0.5, 9, 0, 7.5, 7.5, 7.5), (7.5, 11, 1, 6, 6, 6),
    (11.5, 15, 0, 4.5, 4.5, 4.5), (-11.5, 16, 0, 4, 4, 4),
    (-3, 12, -4, 6, 6, 6), (5, 12, -4, 6, 6, 6),   # back puffs, seen when it turns
    (1, 15, 4, 5, 4, 5),                            # front cheek under the mouth
]
GW, GH, GAX, GBASE = 36, 22, 18, 21
_L = (-.5, -.75, .45); _n = math.sqrt(sum(c * c for c in _L)); LIGHT = tuple(c / _n for c in _L)

def render3d(theta=0, sx=1, sy=1):
    """Ray-casts the ellipsoids rotated theta degrees about the vertical axis.
    Returns the shaded grid and the depth of the front surface at the mouth."""
    th = math.radians(theta); c, s = math.cos(th), math.sin(th)
    pf = [(x * sx, GBASE - (GBASE - y) * sy, z * sx, a * sx, b * sy, cc * sx) for x, y, z, a, b, cc in P3]
    top = min(y - b for _, y, _, _, b, _ in pf)
    g = [["."] * GW for _ in range(GH)]
    for py in range(GH):
        v = py + .5
        if v > GBASE: continue
        for px in range(GW):
            u = px + .5 - GAX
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
                    Q0, Q1, Q2 = A0 + t * D0, A1, A2 + t * D2
                    nx, ny, nz = Q0 / a ** 2, Q1 / b ** 2, Q2 / cc ** 2
                    n = math.sqrt(nx * nx + ny * ny + nz * nz)
                    nx, ny, nz = nx / n, ny / n, nz / n
                    best = (t, (nx * c + nz * s, ny, -nx * s + nz * c))
            if best:
                nv = best[1]
                lam = sum(p * q for p, q in zip(nv, LIGHT)) * .5 + .5
                fall = (v - top) / max(1, GBASE - top)
                val = max(0, min(1, lam * .75 + (1 - fall) * .35 - .08))
                g[py][px] = str(3 - int(round(val * 2)))
    return g

MOUTHS34 = {"smile": ["K..K", ".KK."], "o": [".K.", "K3K", ".K."], "grin": ["KKKK", "K33K", ".KK."], "flat": ["KKK"]}
FRONT_Z = 8.6   # how far the face sits in front of the axis

def body(f, mouth, theta=0):
    sx, sy = SQ[f]
    g = render3d(theta, sx, sy)
    th = math.radians(theta)
    if math.cos(th) > .3:   # the face is turned toward us
        m, (mx, my) = MOUTHS[mouth]
        if abs(math.sin(th)) > .3: m = MOUTHS34[mouth]
        u = FRONT_Z * sx * math.sin(th)
        stamp(g, m, round(GAX + u - len(m[0]) / 2), round(GBASE - (GBASE - my) * sy))
    return g

def compose(f="n", dy=0, legs=("down", "down"), hands=("rest", "rest"), mouth="smile",
            lean=0, prop=None, fx=(), dark=0, rain=None, bolt=None):
    """Front-view pose. lean shifts the body sideways over planted feet.
    legs: "down", "air", "sit" or a lift in pixels. fx: [(symbol, x, y)].
    prop: where the carried item is: "hand" (on the right mitten), "head" or "ground".
    dark: 0-3, how far the cloud has turned into a storm cloud. rain: frame number, or
    (frame, column gap). bolt: "l" or "r" for a lightning bolt under that side."""
    g = blank(W, H)
    by = H - 28 + dy
    paste(g, body(f, mouth), BX + 17 - GAX + lean, by)
    bottom = by + 20
    if prop == "head":        # perched on the top puff, riding the breathing
        top = min(y for y in range(H) for x in range(28 + lean, 32 + lean) if g[y][x] != ".")
        place_item(g, 30 + lean, top + 1)
    for i, lx in enumerate((BX + 12, BX + 20)):
        st = legs[i]
        if st == "sit":   # legs out toward the viewer: short stubs ending in shoe soles
            o = -1 if i == 0 else 1
            for k in range(3):
                for t in (0, 1):
                    g[bottom - 1 + k][lx + lean + o * k + t] = "L"
            paste(g, from_strings(SOLE), lx + lean + o * 3 - 1, H - 3)
            continue
        fy = H - 2 if st == "down" else bottom + 4 if st == "air" else H - 2 - int(st)
        fy = max(fy, bottom + 2)
        line(g, lx + lean, bottom + 1, lx, fy - 1, "L", 2)
        paste(g, from_strings(SHOE_L if i == 0 else SHOE_R), lx - 2 if i == 0 else lx, fy)
    srow = by + 14 - {"n": 0, "t": 1, "s": -1}[f]
    for right, pose in ((False, hands[0]), (True, hands[1])):
        sx = side(g, srow, left=not right)
        (ex, ey), st, (px, py), *over = POSES[pose]
        o = 1 if right else -1
        (oline if over else line)(g, sx, srow, sx + ex * o, srow + ey, "L")
        w = len(st[0])
        if right: paste(g, from_strings(st), sx + px, srow + py)
        else: paste(g, from_strings(mirror(st)), sx - px - w + 1, srow + py)
        if right and prop == "hand":
            place_item(g, sx + px + w / 2, srow + py + 1)
    if dark:   # recolor body and mittens; the mouth flips to a light color once the body is dark
        tr = DARK_MAP[dark]
        g = [[ch.translate(tr) for ch in row] for row in g]
        if dark >= 2: g = [["k" if ch == "K" else ch for ch in row] for row in g]
    xs = [x for x, ch in enumerate(g[bottom]) if ch != "."]
    if rain is not None:
        fr, gap = rain if isinstance(rain, tuple) else (rain, 4)
        for n, x in enumerate(range(min(xs) + 1, max(xs), gap)):
            y = bottom + 1 + (RAIN_PHASE[n % 8] + fr * 2) % 8
            for yy in (y, y + 1):
                if yy < H and g[yy][x] == ".": g[yy][x] = "D"
    if bolt:
        rows = FX["bolt"] if bolt == "l" else mirror(FX["bolt"])
        paste(g, from_strings(rows), min(xs) + 1 if bolt == "l" else max(xs) - 5, bottom + 2)
    for name, x, y in fx:
        paste(g, from_strings(FX[name]), x, y)
    if prop == "ground":      # between the feet, behind every part of the cloud
        place_item(g, 30, H, over=False)
    return g

def pose(k):
    """A frame is compose() kwargs, or compose_dir() kwargs when it has a 'theta'."""
    global ANCHOR
    ANCHOR = None
    return compose_dir(**k) if "theta" in k else compose(**k)

def anchor_of(k):
    """The item anchor for a frame, or None when the item is hidden or absent."""
    pose(k)
    return dict(ANCHOR) if ANCHOR else None

VIEWS = [(0, "Front"), (45, "3/4 right"), (90, "Side right"), (135, "Back 3/4 right"),
         (180, "Back"), (225, "Back 3/4 left"), (270, "Side left"), (315, "3/4 left")]

def oline(g, x0, y0, x1, y1, ch):
    """Like line(), but draws over what is already there."""
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        if 0 <= y0 < len(g) and 0 <= x0 < len(g[0]): g[y0][x0] = ch
        if x0 == x1 and y0 == y1: break
        e2 = 2 * err
        if e2 >= dy: err += dy; x0 += sx
        if e2 <= dx: err += dx; y0 += sy

def compose_dir(theta, f="n", mouth="smile", dy=0,
                legs=((-4.5, 0, 0), (4.5, 0, 0)), arms=((-14.5, 0, 0), (14.5, 0, 0)),
                ground=None, carry=None, head=False):
    """Draws the cloud facing theta degrees. legs: (x, z, lift); arms: (x, hand z, hand dy[, hand x shift]).
    x runs across the body, z runs forward (the way the face points).
    ground: the item lies between the feet. carry: the item rests on the x > 0 hand. head: on its head."""
    g = blank(W, H)
    th = math.radians(theta); c, s = math.cos(th), math.sin(th)
    CX, by = 30, H - 28 + dy
    bottom = by + 20
    for x, z, lift in sorted(legs, key=lambda l: -l[0] * s + l[1] * c):   # far leg first
        lx = round(CX + x * c + z * s) - 1
        foot = H - 2 - lift
        oline(g, lx, bottom + 1, lx, foot - 1, "L"); oline(g, lx + 1, bottom + 1, lx + 1, foot - 1, "L")
        if s > .35: shoe, ox = SHOE_R, -1          # facing right: toes point right
        elif s < -.35: shoe, ox = SHOE_L, -1       # facing left: toes point left
        elif c < 0: shoe, ox = HEEL, -1            # facing away: we only see heels
        else: shoe, ox = (SHOE_L, -2) if lx < CX else (SHOE_R, 0)   # facing us: toes out
        paste(g, from_strings(shoe), lx + ox, foot)
    parts = []
    for x, z, hdy, *shift in arms:
        hx = x + (5.5 if x > 0 else -5.5) + (shift[0] if shift else 0)
        parts.append((-x * s + z * c, x, (round(CX + x * c), by + 14), (round(CX + hx * c + z * s), by + 20 + hdy)))
    def draw_arm(sx_, sh, hand, over):
        (x0, y0), (x1, y1) = sh, hand
        (oline if over else line)(g, x0, y0, x1, y1 - 2, "L")
        rows = from_strings(OPEN if sx_ > 0 else mirror(OPEN))
        for j, row in enumerate(rows):
            for k, ch in enumerate(row):
                yy, xx = y1 - 3 + j, x1 - 3 + k
                if ch != "." and 0 <= yy < H and 0 <= xx < W and (over or g[yy][xx] == "."):
                    g[yy][xx] = ch
        if carry and sx_ > 0:              # the item sits on top of the carrying mitten
            place_item(g, x1 + .5, y1 - 2, over)
    for d, sx_, sh, hand in sorted(parts):
        if d < -.5: draw_arm(sx_, sh, hand, False)
    bg = body(f, mouth, theta)
    for y, row in enumerate(bg):
        for x, ch in enumerate(row):
            if ch != "." and 0 <= by + y < H: g[by + y][CX - GAX + x] = ch
    for d, sx_, sh, hand in sorted(parts):
        if d >= -.5: draw_arm(sx_, sh, hand, True)
    if head:                  # perched on the top of the head, riding the walk's bob (as in compose)
        top = min(y for y in range(H) for x in range(CX - 2, CX + 2) if g[y][x] != ".")
        place_item(g, CX, top + 1)
    if ground:                # between the feet, behind every part of the cloud
        place_item(g, CX, H, over=False)
    return g

def compose_turn(theta, f="n", mouth="smile", head=False):
    return compose_dir(theta, f, mouth, head=head)

STRIDE, SWING = 4, 4
def walk_pose(theta, p, head=False):
    """4-frame walk: contact, passing (body up, back foot lifted), contact, passing."""
    Z, A = STRIDE, SWING
    if p == 0: legs, arms, dy = ((-4.5, Z, 0), (4.5, -Z, 0)), ((-14.5, -A, 0), (14.5, A, -1)), 0
    elif p == 1: legs, arms, dy = ((-4.5, 0, 0), (4.5, 0, 2)), ((-14.5, 0, 0), (14.5, 0, 0)), -1
    elif p == 2: legs, arms, dy = ((-4.5, -Z, 0), (4.5, Z, 0)), ((-14.5, A, -1), (14.5, -A, 0)), 0
    else: legs, arms, dy = ((-4.5, 0, 2), (4.5, 0, 0)), ((-14.5, 0, 0), (14.5, 0, 0)), -1
    return compose_dir(theta, dy=dy, legs=legs, arms=arms, head=head)

R = ("rest", "rest")
ANIMS = [
  ("idle", "Idle", "Breathes in and out with a soft squash and stretch.", 2.4,
   [(0, {}), (25, dict(f="t")), (50, {}), (75, dict(f="s"))]),
  ("walk", "Walk", "Marches in place. Arms swing against the legs and the body dips on each step.", .8,
   [(0, dict(legs=("2", "down"), hands=("rest", "lift"))), (25, dict(dy=1)),
    (50, dict(legs=("down", "2"), hands=("lift", "rest"))), (75, dict(dy=1))]),
  ("jump", "Jump", "Crouches, springs up with fists raised, then lands with a squash.", 1.6,
   [(0, {}), (14, dict(f="s", dy=2)),
    (28, dict(f="t", dy=-7, legs=("air", "air"), hands=("up", "up"), mouth="o")),
    (42, dict(dy=-11, legs=("air", "air"), hands=("cheer", "cheer"), mouth="grin")),
    (58, dict(dy=-6, legs=("air", "air"), hands=("lift", "lift"), mouth="o")),
    (72, dict(f="s", dy=2)), (84, {})]),
  ("wave", "Wave", "Raises one mitten and waves hello.", 1.2,
   [(0, dict(hands=("rest", "up"))), (25, dict(f="t", hands=("rest", "up2"))),
    (50, dict(hands=("rest", "up"))), (75, dict(f="t", hands=("rest", "up2")))]),
  ("cheer", "Cheer", "Both fists up, hopping with a big grin.", .9,
   [(0, dict(hands=("cheer", "cheer"), mouth="grin")),
    (25, dict(f="t", dy=-3, legs=("air", "air"), hands=("cheer", "cheer"), mouth="grin")),
    (50, dict(hands=("cheer", "cheer"), mouth="grin")),
    (75, dict(f="s", dy=1, hands=("cheer", "cheer"), mouth="grin"))]),
  ("thumb", "Thumbs up", "Pops a thumbs-up, holds it, then relaxes.", 3,
   [(0, {}), (15, dict(f="t", hands=("rest", "thumb"), mouth="grin")),
    (30, dict(hands=("rest", "thumb"), mouth="grin")), (45, dict(f="t", hands=("rest", "thumb"), mouth="grin")),
    (60, dict(hands=("rest", "thumb"), mouth="grin")), (80, {})]),
  ("peace", "Peace", "Throws up a peace sign and bounces a little.", 3,
   [(0, {}), (15, dict(f="t", hands=("rest", "peace"), mouth="grin")),
    (30, dict(hands=("rest", "peace"), mouth="grin")), (45, dict(f="s", hands=("rest", "peace"), mouth="grin")),
    (60, dict(hands=("rest", "peace"), mouth="grin")), (80, {})]),
  ("point", "Point", "Points off to the side, as if saying “that way”.", 2.4,
   [(0, {}), (15, dict(hands=("rest", "point"))), (35, dict(f="t", hands=("rest", "point"))),
    (55, dict(hands=("rest", "point"))), (75, dict(f="s", hands=("rest", "point"))), (90, {})]),
  ("shrug", "Shrug", "Palms up, shoulders up, flat mouth. Who knows?", 2.4,
   [(0, {}), (20, dict(f="s", hands=("shrug", "shrug"), mouth="flat")),
    (30, dict(f="t", dy=-1, hands=("shrug", "shrug"), mouth="flat")),
    (70, dict(hands=("shrug", "shrug"), mouth="flat")), (85, {})]),
]

SIT = dict(dy=4, legs=("sit", "sit"))
CROUCH = dict(f="s", dy=3)
AIR = ("air", "air")
UPARMS = ((-14.5, 0, -9), (14.5, 0, -9))
EMOTES = [
  ("sit", "Sit down", "Crouches, plops down with its feet out front, breathes a while, then gets back up.", 4.8,
   [(0, {}), (8, CROUCH), (16, SIT), (34, dict(SIT, f="t")), (52, SIT), (70, dict(SIT, f="t")), (88, CROUCH)]),
  ("love", "Love", "Hands on cheeks, swaying, with hearts drifting up.", 2.4,
   [(0, dict(hands=("cheek", "cheek"), lean=-1, fx=[("heart_s", 42, 9)])),
    (25, dict(f="t", hands=("cheek", "cheek"), lean=1, mouth="grin", fx=[("heart", 43, 4)])),
    (50, dict(hands=("cheek", "cheek"), lean=-1, fx=[("heart", 45, 0), ("heart_s", 11, 9)])),
    (75, dict(f="t", hands=("cheek", "cheek"), lean=1, mouth="grin", fx=[("heart", 8, 3)]))]),
  ("laugh", "Laugh", "Mouth wide open, shaking up and down.", .7,
   [(0, dict(f="t", dy=-1, hands=("lift", "lift"), mouth="laugh", fx=[("ha_l", 12, 9), ("ha_r", 45, 9)])),
    (25, dict(f="s", dy=1, hands=("lift", "lift"), mouth="laugh")),
    (50, dict(f="t", dy=-1, hands=("lift", "lift"), mouth="laugh", fx=[("ha_l", 10, 7), ("ha_r", 47, 7)])),
    (75, dict(f="s", dy=1, hands=("lift", "lift"), mouth="laugh"))]),
  ("dance", "Dance", "Sways side to side over planted feet, one arm up at a time.", 1.6,
   [(0, dict(lean=-2, hands=("up", "rest"), mouth="grin", fx=[("note", 46, 4)])),
    (25, dict(f="s", dy=1, mouth="grin", fx=[("note", 48, 1)])),
    (50, dict(lean=2, hands=("rest", "up"), mouth="grin", fx=[("note", 9, 4)])),
    (75, dict(f="s", dy=1, mouth="grin", fx=[("note", 7, 1)]))]),
  ("sleep", "Sleep", "Sits and dozes, breathing slowly while Zs float away.", 4,
   [(0, dict(SIT, mouth="o", fx=[("z", 43, 12)])),
    (25, dict(SIT, f="s", mouth="o", fx=[("z", 45, 9)])),
    (50, dict(SIT, mouth="o", fx=[("z", 46, 6), ("Z", 50, 1)])),
    (75, dict(SIT, f="s", mouth="o", fx=[("Z", 52, 0)]))]),
  ("surprise", "Surprised", "A little startled hop with an exclamation mark.", 1.8,
   [(0, {}), (10, dict(f="s", dy=1, mouth="o")),
    (20, dict(f="t", dy=-3, legs=AIR, hands=("lift", "lift"), mouth="o", fx=[("bang", 29, 0)])),
    (34, dict(hands=("lift", "lift"), mouth="o", fx=[("bang", 29, 3)])),
    (50, dict(f="t", hands=("lift", "lift"), mouth="o", fx=[("bang", 29, 2)])),
    (66, dict(hands=("lift", "lift"), mouth="o", fx=[("bang", 29, 3)])), (82, dict(mouth="o"))]),
  ("spin", "Spin", "A quick twirl on the spot with both arms up.", 1.0,
   [(i * 12.5, dict(theta=t, mouth="grin", arms=UPARMS)) for i, (t, _) in enumerate(VIEWS)]),
]
EXPRESSIONS = [
  ("excited", "Excited", "Big open mouth, arms pumping, bouncing fast with sparkles.", .7,
   [(0, dict(f="t", dy=-3, legs=AIR, hands=("up", "up"), mouth="laugh", fx=[("spark", 6, 3), ("spark_s", 50, 12)])),
    (25, dict(f="s", dy=1, hands=("up2", "up2"), mouth="laugh", fx=[("spark_s", 7, 6), ("spark", 49, 2)])),
    (50, dict(f="t", dy=-3, legs=AIR, hands=("up", "up"), mouth="laugh", fx=[("spark_s", 4, 12), ("spark", 51, 5)])),
    (75, dict(f="s", dy=1, hands=("up2", "up2"), mouth="laugh", fx=[("spark", 5, 1), ("spark_s", 52, 8)]))]),
  ("sad", "Sad", "Droops with a frown and limp arms while rain falls from underneath.", 1.6,
   [(i * 12.5, dict(hands=("hang", "hang"), mouth="frown", rain=i, **(dict(f="s", dy=1) if i < 4 else {})))
    for i in range(8)]),
  ("angry", "Angry", "Turns into a thunderstorm: rises off the ground, dark and shaking, with lightning, flashes and heavy rain.", 1.2,
   [(i * 12.5, dict(dy=-4, legs=AIR, hands=("fist", "fist"), mouth="zig", lean=(-1 if i % 2 == 0 else 1),
                    f=("s" if i % 2 else "n"), rain=(i, 3), dark=(0 if i in (2, 5) else 3),
                    bolt={2: "r", 3: "r", 5: "l", 6: "l"}.get(i)))
    for i in range(8)]),
  ("confused", "Confused", "Hand on chin under a question mark, slowly clouding over from its normal color to dark, then clearing.", 4,
   [(0, dict(lean=-1, hands=("rest", "chin"), mouth="wavy", fx=[("what", 40, 3)])),
    (14, dict(lean=-1, f="t", hands=("rest", "chin"), mouth="wavy", dark=1, fx=[("what", 40, 1)])),
    (28, dict(lean=1, hands=("rest", "chin"), mouth="wavy", dark=2, fx=[("what", 43, 3)])),
    (42, dict(lean=1, f="t", hands=("rest", "chin"), mouth="wavy", dark=3, fx=[("what", 43, 1)])),
    (56, dict(lean=-1, hands=("rest", "chin"), mouth="wavy", dark=3, fx=[("what", 40, 3)])),
    (70, dict(lean=-1, f="t", hands=("rest", "chin"), mouth="wavy", dark=3, fx=[("what", 40, 1)])),
    (84, dict(lean=1, hands=("rest", "chin"), mouth="wavy", dark=1, fx=[("what", 43, 3)]))]),
]
# ── pick up, show, keep, carry: works for any item, see PROPS and place_item() ──
def timeline(steps):
    """[(milliseconds, frame)] -> (seconds, [(percent, frame)])"""
    total = sum(ms for ms, _ in steps); out, acc = [], 0
    for ms, k in steps:
        out.append((round(acc / total * 100, 3), k)); acc += ms
    return total / 1000, out

WIDE = ((-5.5, 0, 0), (5.5, 0, 0))                       # knees out in the squat
REACH = ((-14.5, 9, 1, 15), (14.5, 9, 1, -15))           # both hands forward and down to the ground
GRAB = ((-14.5, 9, 1, 17), (14.5, 9, 1, -17))            # hands closed around the item
HOLD = ((-14.5, 9, -6, 12), (14.5, 9, -6, -12))          # held in front of the chest
SHOW = dict(hands=("rest", "lift"), prop="hand")
PICKUP_STEPS = [
    (300, dict(theta=0, ground=True)),                                   # standing over it, facing you
    (65, dict(theta=45, ground=True)), (65, dict(theta=90, ground=True)), (65, dict(theta=135, ground=True)),
    (200, dict(theta=180, ground=True)),                                 # back to you
    (250, dict(theta=180, f="s", dy=1, ground=True)),                    # leans to look down at it
    (195, dict(theta=180, f="s", dy=3, legs=WIDE, ground=True)),         # squat
    (300, dict(theta=180, f="s", dy=4, legs=WIDE, arms=REACH, ground=True)),   # reach
    (450, dict(theta=180, f="s", dy=4, legs=WIDE, arms=GRAB)),           # grab: it leaves the ground
    (360, dict(theta=180, f="t", dy=1, arms=HOLD)),                      # rise
    (445, dict(theta=180, arms=HOLD)),                                   # standing, holding it in front
    (65, dict(theta=225, arms=HOLD, carry=True)), (65, dict(theta=270, arms=HOLD, carry=True)),
    (65, dict(theta=315, arms=HOLD, carry=True)),                        # turns on round, item in hand
    (400, dict(SHOW, mouth="grin")),                                     # facing you, holding it up
]
SHOW_STEPS = [(600, dict(SHOW)), (600, dict(SHOW, f="t", mouth="grin"))]
KEEP_STEPS = [
    (150, dict(SHOW, mouth="grin")),
    (250, dict(hands=("rest", "up2"), prop="hand", f="t", mouth="grin")),    # halfway up
    (490, dict(hands=("rest", "head"), prop="head", mouth="grin")),          # sets it on its head
    (310, dict(prop="head")),
]
CARRY_STEPS = [(600, dict(prop="head")), (600, dict(prop="head", f="t")),
               (600, dict(prop="head")), (600, dict(prop="head", f="s"))]
TAKE_STEPS = [                                                               # the reverse of keeping it
    (250, dict(prop="head")),
    (450, dict(hands=("rest", "head"), prop="head")),                        # reaches up and takes it
    (250, dict(hands=("rest", "up2"), prop="hand", f="t")),                  # halfway down
    (350, dict(SHOW)),                                                       # holding it out again
]
PUTDOWN_STEPS = [                                                            # the reverse of picking it up
    (300, dict(SHOW)),
    (65, dict(theta=315, arms=HOLD, carry=True)), (65, dict(theta=270, arms=HOLD, carry=True)),
    (65, dict(theta=225, arms=HOLD, carry=True)),                        # turns away, item in hand
    (300, dict(theta=180, arms=HOLD)),                                   # back to you, holding it in front
    (300, dict(theta=180, f="s", dy=3, legs=WIDE, arms=GRAB)),           # squats
    (450, dict(theta=180, f="s", dy=4, legs=WIDE, arms=REACH, ground=True)),   # sets it down
    (250, dict(theta=180, f="s", dy=1, ground=True)),                    # lets go, still looking at it
    (300, dict(theta=180, ground=True)),                                 # stands
    (65, dict(theta=135, ground=True)), (65, dict(theta=90, ground=True)), (65, dict(theta=45, ground=True)),
    (400, dict(theta=0, ground=True)),                                   # facing you, the item at its feet
]
PICKUP = [
  ("pickup", "Pick up", "Turns its back, leans to look, squats and reaches, then turns on round holding the item up.", *timeline(PICKUP_STEPS)),
  ("show-item", "Show", "Holds the item up on one mitten while it talks. Loops until the user decides.", *timeline(SHOW_STEPS)),
  ("keep-item", "Keep", "If the user keeps it: lifts the item up and sets it on its head.", *timeline(KEEP_STEPS)),
  ("carry-item", "Carry", "Idles with the item riding on its head.", *timeline(CARRY_STEPS)),
  ("take-item", "Take off head", "Takes the carried item down from its head and holds it out again.", *timeline(TAKE_STEPS)),
  ("put-down", "Put down", "If the user does not keep it: turns away, squats, sets the item on the ground and turns back.", *timeline(PUTDOWN_STEPS)),
]
FULL_STEPS = PICKUP_STEPS[:-1] + SHOW_STEPS * 2 + KEEP_STEPS[1:] + CARRY_STEPS + TAKE_STEPS[1:] + PUTDOWN_STEPS[1:]

ALL_ANIMS = ANIMS + EMOTES + EXPRESSIONS + PICKUP

def kf(name, frames):
    return "@keyframes " + name + " {\n" + "\n".join(f"  {p}% {{ box-shadow: {s}; }}" for p, s in frames) + "\n}"

def item_shadow(name):
    """Box-shadow pixels for an item, drawn up and outward from its anchor point."""
    rows = PROPS[name]; w, h = len(rows[0]), len(rows)
    left = w // 2 if w % 2 == 0 else (w + 1) // 2
    return ", ".join(f"{i - left + 1}em {j - h + 1}em var({COLORS[ch]})"
                     for j, row in enumerate(rows) for i, ch in enumerate(row) if ch != ".")

def item_css(a):
    if a is None: return "opacity: 0;"
    xe, xo = math.floor(a["x"]), math.floor(a["x"] + .5)     # left-center for even / odd item widths
    return (f"opacity: 1; z-index: {2 if a['layer'] == 'front' else 0}; "
            f"transform: translate(calc((var(--odd) * {xo} + (1 - var(--odd)) * {xe}) * 1em), {a['y']}em);")

def item_kf(name, frames):
    return "@keyframes " + name + " {\n" + "\n".join(f"  {p}% {{ {item_css(anchor_of(k))} }}" for p, k in frames) + "\n}"

css, card_groups = [], {}
for group, items in (("basics", ANIMS), ("emotes", EMOTES), ("expressions", EXPRESSIONS), ("pickup", PICKUP)):
    cards = card_groups[group] = []
    for key, title, desc, dur, frames in items:
        fr = [(p, shadows(pose(k), COLORS)) for p, k in frames]
        uniq = len({s for _, s in fr})
        css.append(f".a-{key} .sprite {{ box-shadow: {fr[0][1]}; animation: a-{key} {dur}s step-end infinite; }}\n" + kf("a-" + key, fr))
        item_el = ""
        if group == "pickup":
            item_el = '<div class="item"></div>'
            css.append(f".a-{key} .item {{ {item_css(anchor_of(frames[0][1]))} animation: it-{key} {dur}s step-end infinite; }}\n" + item_kf("it-" + key, frames))
        cards.append(f"""
    <article class="card a-{key}">
      <div class="stage"><div class="actor" role="img" aria-label="Cloud animation: {title}"><div class="sprite"></div>{item_el}</div></div>
      <div class="info"><div class="name-row"><h3>{title}</h3><span class="meta">{uniq} frames · {dur}s</span></div><p>{desc}</p></div>
    </article>""")

# ── the whole pick-up story in one loop, for the preview ──
_fd, _ff = timeline(FULL_STEPS)
_fs = [(p, shadows(pose(k), COLORS)) for p, k in _ff]
css.append(f".a-full .sprite {{ box-shadow: {_fs[0][1]}; animation: a-full {_fd}s step-end infinite; }}\n" + kf("a-full", _fs))
css.append(f".a-full .item {{ {item_css(anchor_of(_ff[0][1]))} animation: it-full {_fd}s step-end infinite; }}\n" + item_kf("it-full", _ff))
FULL_SECONDS = _fd
ITEM_NAMES = list(PROPS)
ITEM_CSS = "\n".join(
    f"body:has(#it-{n}:checked) .item {{ --odd: {len(PROPS[n][0]) % 2}; }}\n"
    f"body:has(#it-{n}:checked) .item::before {{ box-shadow: {item_shadow(n)}; }}" for n in ITEM_NAMES)
ITEM_PICKER = '<fieldset class="pills"><legend>Item</legend>' + "".join(
    f'<input type="radio" name="it" id="it-{n}"{" checked" if i == 0 else ""}><label for="it-{n}">{n.capitalize()}</label>'
    for i, n in enumerate(ITEM_NAMES)) + "</fieldset>"

# ── turnaround: 8 views, one spin ──
turn_sh = [(i * 12.5, shadows(compose_turn(t), COLORS)) for i, (t, _) in enumerate(VIEWS)]
turn_css = [f".turn-stage .sprite {{ box-shadow: {turn_sh[0][1]}; animation: turn 2.4s step-end infinite; }}",
            ".turn-stage.slow .sprite { animation-duration: 6.4s; }",
            kf("turn", turn_sh)]
view_html = []
for i, (t, name) in enumerate(VIEWS):
    turn_css.append(f".v-{i} .sprite {{ box-shadow: {turn_sh[i][1]}; }}")
    view_html.append(f'<figure class="view v-{i}"><div class="vstage"><div class="actor" role="img" aria-label="{name} view"><div class="sprite"></div></div></div><figcaption><b>{name}</b> · {t}°</figcaption></figure>')

# ── 8-direction walk ──
WALK_DUR = .8
walk_css, sheet_rows = [], []
for t, name in VIEWS:
    fr = [(p * 25, shadows(walk_pose(t, p), COLORS)) for p in range(4)]
    walk_css.append(f".wk-{t} {{ box-shadow: {fr[0][1]}; animation: wk-{t} {WALK_DUR}s step-end infinite; }}\n" + kf(f"wk-{t}", fr))
    cells = "".join(
        f'<td><div class="cell"><div class="actor"><div class="sprite wk-{t} still" style="animation-delay: -{p * WALK_DUR / 4:.2f}s"></div></div></div></td>'
        for p in range(4))
    sheet_rows.append(f'<tr><th scope="row">{name}<span>{t}°</span></th>{cells}</tr>')

# Loop path for the demo: segment direction, start and end point in % of the stage
PATH = [(90, (28, 30), (72, 30)), (45, (72, 30), (84, 55)), (0, (84, 55), (84, 72)),
        (315, (84, 72), (72, 96)), (270, (72, 96), (28, 96)), (225, (28, 96), (16, 72)),
        (180, (16, 72), (16, 55)), (135, (16, 55), (28, 30))]
SW, SH = 1100, 460          # assumed stage size, used only to keep walking speed even
lens = [((b[0] - a[0]) * SW / 100) ** 2 + ((b[1] - a[1]) * SH / 100) ** 2 for _, a, b in PATH]
lens = [l ** .5 for l in lens]; total = sum(lens)
LOOP = round(total / 85, 1)  # ~85 px per second
pos_kf, show_kf, acc = [], {}, 0
for (t, a, b), L in zip(PATH, lens):
    p0, p1 = acc / total * 100, (acc + L) / total * 100
    pos_kf.append(f"  {p0:.3f}% {{ left: {a[0]}%; top: {a[1]}%; }}")
    show_kf[t] = (p0, p1); acc += L
pos_kf.append(f"  100% {{ left: {PATH[0][1][0]}%; top: {PATH[0][1][1]}%; }}")
walk_css.append("@keyframes roam {\n" + "\n".join(pos_kf) + "\n}")
walk_css.append(f".walker {{ animation: roam {LOOP}s linear infinite; }}")
for t, (p0, p1) in show_kf.items():
    first = f"  0% {{ opacity: 0; }}\n" if p0 > 0 else ""
    walk_css.append(f"@keyframes show-{t} {{\n{first}  {p0:.3f}% {{ opacity: 1; }}\n  {p1:.3f}% {{ opacity: 0; }}\n}}")
    walk_css.append(f".walker .wk-{t} {{ opacity: 0; animation: wk-{t} {WALK_DUR}s step-end infinite, show-{t} {LOOP}s step-end infinite; }}")
WALKER = "".join(f'<div class="sprite wk-{t}"></div>' for t, _ in VIEWS)
PAD = [(225, "↖"), (180, "↑"), (135, "↗"), (270, "←"), (None, ""), (90, "→"), (315, "↙"), (0, "↓"), (45, "↘")]
NAMES = dict(VIEWS)
pad_html = "".join(
    '<div class="pad-center"><span>8-way</span>walk cycle</div>' if t is None else
    f'<figure class="pad-tile"><div class="cell"><div class="actor" role="img" aria-label="Walking {NAMES[t]}"><div class="sprite wk-{t}"></div></div></div><figcaption><b>{arrow}</b> {NAMES[t]}</figcaption></figure>'
    for t, arrow in PAD)

gest_css, gest_html = [], []
for i, (name, st) in enumerate(GESTURES):
    gest_css.append(f".g-{i} .hand {{ width: {len(st[0])}em; height: {len(st)}em; }} .g-{i} .hand i {{ box-shadow: {shadows(from_strings(st), COLORS)}; }}")
    gest_html.append(f'<figure class="g-{i}"><div class="tile"><div class="hand" role="img" aria-label="{name} mitten"><i></i></div></div><figcaption>{name}</figcaption></figure>')

def mm_vars(c): return f"--t1: {c[2]}; --t2: {c[3]}; --t3: {c[4]}; --k: {c[5]}; --limb: {c[6]};"
order = sorted(MM, key=lambda c: c[0] != "babyblue")
CW_CSS = "\n".join(f"body:has(#mm-{c[0]}:checked) main {{ {mm_vars(c)} }}\n.sw-{c[0]} {{ {mm_vars(c)} }}" for c in MM)
SWATCHES = "".join(
    f'<span class="sw"><input type="radio" name="mm" id="mm-{c[0]}"{" checked" if c[0] == "babyblue" else ""}>'
    f'<label for="mm-{c[0]}" class="sw-{c[0]}" title="{c[1]}"><span class="vh">{c[1]}</span></label></span>' for c in order)
BB = next(c for c in MM if c[0] == "babyblue")

if __name__ == "__main__":
    for k in (dict(hands=("thumb", "peace")), dict(hands=("point", "shrug"), mouth="grin"), dict(dy=-11, legs=("air", "air"), hands=("cheer", "cheer"))):
        show(compose(**k))

PAGE = f"""<title>Cloud Crew</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Pixelify+Sans:wght@500;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap">
<style>
/* Layout: color bar, a 3 × 3 sheet of animations, then a strip of mitten gestures. Single dusk-arcade look, deliberately dark; stages are white. */
:root {{
  color-scheme: dark;
  --bg: #17142a; --surface: #211c38; --line: #3a3360;
  --fg: #ece8f7; --muted: #a9a1c8; --accent: #e9b949;
  --font-display: "Pixelify Sans", "Courier New", monospace;
  --font-body: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;
  --font-code: "JetBrains Mono", ui-monospace, "SFMono-Regular", Menlo, monospace;
  {mm_vars(BB)}
  {" ".join(f"{k}: {v};" for k, v in FX_COLORS.items())}
  --px: 5px;
}}
* {{ box-sizing: border-box; }}
body {{ background: var(--bg); color: var(--fg); font: 400 16px/1.6 var(--font-body); }}
.wrap {{
  max-width: 1180px; margin: 0 auto; padding-block: 40px 72px;
  padding-left: max(16px, env(safe-area-inset-left, 0px));
  padding-right: max(16px, env(safe-area-inset-right, 0px));
  display: grid; gap: 32px;
}}
header {{ display: grid; gap: 10px; }}
.eyebrow {{ font: 500 12px/1 var(--font-code); letter-spacing: .12em; text-transform: uppercase; color: var(--accent); }}
h1 {{ font: 700 clamp(36px, 7vw, 60px)/1.1 var(--font-display); margin: 0; }}
h2 {{ font: 700 26px/1.1 var(--font-display); margin: 0; }}
h3 {{ font: 700 20px/1.2 var(--font-display); margin: 0; }}
p {{ margin: 0; max-width: 65ch; }}
.lede {{ color: var(--muted); font-size: 18px; }}
section {{ display: grid; gap: 16px; }}

.controls {{ display: flex; flex-wrap: wrap; gap: 14px 36px; padding: 14px 16px; background: var(--surface); border: 2px solid var(--line); }}
fieldset {{ border: 0; margin: 0; padding: 0; display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }}
legend {{ float: left; margin-right: 8px; font: 500 12px/1 var(--font-code); letter-spacing: .1em; text-transform: uppercase; color: var(--muted); }}
.sw input {{ position: absolute; opacity: 0; pointer-events: none; }}
.sw label {{ display: block; width: 28px; height: 28px; cursor: pointer; background: var(--t2); border: 3px solid var(--line); box-shadow: inset 0 -7px 0 var(--t3); }}
.sw input:checked + label {{ border-color: var(--fg); }}
.sw input:focus-visible + label {{ outline: 3px solid var(--accent); outline-offset: 2px; }}
.vh {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }}

.sheet {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; }}
.sheet.four {{ grid-template-columns: repeat(4, minmax(0, 1fr)); }}
.sprite {{ z-index: 1; }}
.item {{ position: absolute; left: 0; top: 0; width: 0; height: 0; --odd: 0; }}
.item::before {{ content: ""; position: absolute; left: -1em; top: -1em; width: 1em; height: 1em; box-shadow: {item_shadow(ITEM_NAMES[0])}; }}
.pills {{ gap: 6px; }}
.pills input {{ position: absolute; opacity: 0; pointer-events: none; }}
.pills label {{ cursor: pointer; font: 500 14px/1 var(--font-display); padding: 7px 11px; border: 2px solid var(--line); background: var(--surface); color: var(--fg); }}
.pills input:checked + label {{ background: var(--accent); color: #17142a; border-color: var(--accent); }}
.pills input:focus-visible + label {{ outline: 3px solid var(--accent); outline-offset: 2px; }}
.pick {{ display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 7fr); gap: 16px; align-items: stretch; }}
.pick-stage {{ position: relative; background: #fff; border: 2px solid var(--line); min-height: 320px; display: grid; place-items: center; overflow: hidden; }}
.pick-stage .actor {{ --px: 6px; }}
.sheet.two {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
.sheet.two .actor {{ --px: 3px; }}
.sheet.two .stage {{ height: 140px; }}
@media (max-width: 960px) {{ .pick {{ grid-template-columns: 1fr; }} .pick-stage .actor {{ --px: 5px; }} }}
@media (max-width: 600px) {{ .sheet.two {{ grid-template-columns: 1fr; }} .sheet.two .actor {{ --px: 5px; }} .sheet.two .stage {{ height: 230px; }} }}
.sheet.four .actor {{ --px: 4px; }}
.sheet.four .stage {{ height: 200px; }}
.card {{ display: grid; grid-template-rows: auto 1fr; background: var(--surface); border: 2px solid var(--line); min-width: 0; }}
.stage {{ background: #fff; height: 230px; display: grid; place-items: center; overflow: hidden; border-bottom: 2px solid var(--line); }}
.actor {{ {DARK_VARS_CSS} }}
.actor {{ position: relative; font-size: var(--px); width: {W}em; height: {H}em; }}
.sprite, .hand i {{ position: absolute; left: -1em; top: -1em; width: 1em; height: 1em; }}
.info {{ padding: 14px 16px 16px; display: grid; gap: 6px; align-content: start; }}
.name-row {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 4px 12px; }}
.meta {{ font: 500 12px/1 var(--font-code); color: var(--accent); font-variant-numeric: tabular-nums; }}
.info p {{ color: var(--muted); font-size: 15px; }}

.gestures {{ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 16px; }}
.gestures figure {{ margin: 0; display: grid; gap: 8px; }}
.tile {{ background: #fff; border: 2px solid var(--line); height: 140px; display: grid; place-items: center; }}
.hand {{ position: relative; font-size: 11px; }}
.gestures figcaption {{ font: 500 13px/1.2 var(--font-code); color: var(--muted); text-align: center; }}

.turn {{ display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 7fr); gap: 16px; align-items: start; }}
.turn-stage {{ background: #fff; border: 2px solid var(--line); height: 100%; min-height: 300px; display: grid; place-items: center; overflow: hidden; }}
.turn-stage .actor {{ --px: 6px; }}
.views {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; }}
.view {{ margin: 0; display: grid; gap: 6px; }}
.vstage {{ background: #fff; border: 2px solid var(--line); height: 120px; display: grid; place-items: center; overflow: hidden; }}
.vstage .actor {{ --px: 2px; }}
.view figcaption {{ font: 400 12px/1.3 var(--font-code); color: var(--muted); text-align: center; font-variant-numeric: tabular-nums; }}
.view figcaption b {{ color: var(--fg); font-weight: 500; }}
.speed {{ display: flex; gap: 8px; align-items: center; }}
.speed input {{ position: absolute; opacity: 0; pointer-events: none; }}
.speed label {{ cursor: pointer; font: 500 14px/1 var(--font-display); padding: 7px 11px; border: 2px solid var(--line); background: var(--surface); color: var(--fg); }}
.speed input:checked + label {{ background: var(--accent); color: #17142a; border-color: var(--accent); }}
.speed input:focus-visible + label {{ outline: 3px solid var(--accent); outline-offset: 2px; }}
body:has(#spd-slow:checked) .turn-stage .sprite {{ animation-duration: 6.4s; }}
.roam {{ position: relative; background: #fff; border: 2px solid var(--line); height: 460px; overflow: hidden; }}
.walker {{ position: absolute; left: 28%; top: 30%; transform: translate(-50%, -100%); }}
.walker .actor {{ --px: 4px; }}
.roam-note {{ position: absolute; left: 12px; bottom: 10px; font: 500 12px/1.3 var(--font-code); color: #8a86a6; }}
.walk-grid {{ display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 7fr); gap: 16px; align-items: start; }}
.pad {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }}
.pad-tile {{ margin: 0; display: grid; gap: 4px; }}
.cell {{ background: #fff; border: 2px solid var(--line); height: 96px; display: grid; place-items: center; overflow: hidden; }}
.cell .actor {{ --px: 2px; }}
.pad-tile figcaption {{ font: 400 12px/1.3 var(--font-code); color: var(--muted); text-align: center; }}
.pad-tile figcaption b {{ color: var(--accent); font-weight: 500; }}
.pad-center {{ display: grid; place-content: center; text-align: center; font: 700 18px/1.2 var(--font-display); color: var(--fg); border: 2px dashed var(--line); }}
.pad-center span {{ display: block; font: 500 11px/1.4 var(--font-code); letter-spacing: .1em; text-transform: uppercase; color: var(--accent); }}
.sheet-wrap {{ overflow-x: auto; border: 2px solid var(--line); background: var(--surface); }}
table.frames {{ border-collapse: collapse; width: 100%; min-width: 560px; }}
.frames th, .frames td {{ padding: 6px; border-bottom: 1px solid var(--line); }}
.frames thead th {{ font: 500 11px/1 var(--font-code); letter-spacing: .1em; text-transform: uppercase; color: var(--muted); text-align: center; padding-block: 10px; }}
.frames tbody th {{ text-align: left; font: 700 15px/1.2 var(--font-display); white-space: nowrap; padding-left: 12px; }}
.frames tbody th span {{ display: block; font: 400 11px/1.4 var(--font-code); color: var(--muted); }}
.frames .cell {{ height: 84px; }}
.still {{ animation-play-state: paused !important; }}
.sec-head {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px 20px; }}

@media (max-width: 960px) {{ .walk-grid {{ grid-template-columns: 1fr; }} .roam {{ height: 380px; }} }}
@media (max-width: 960px) {{ .turn {{ grid-template-columns: 1fr; }} .turn-stage {{ min-height: 260px; }} }}
@media (max-width: 960px) {{ .sheet, .sheet.four {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} .sheet.four .actor {{ --px: 3px; }} .gestures {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }} }}
@media (max-width: 600px) {{ .sheet, .sheet.four {{ grid-template-columns: 1fr; }} .sheet.four .actor {{ --px: 5px; }} .sheet.four .stage {{ height: 230px; }} :root {{ --px: 5px; }} }}
@media (max-width: 380px) {{ :root {{ --px: 4px; }} }}
@media (prefers-reduced-motion: reduce) {{ .sprite, .item {{ animation-play-state: paused !important; }} }}
{CW_CSS}
{chr(10).join(gest_css)}
{chr(10).join(turn_css)}
{chr(10).join(walk_css)}
{ITEM_CSS}
{chr(10).join(css)}
</style>

<main class="wrap">
  <header>
    <span class="eyebrow">Marshmallow · round mittens · pure CSS</span>
    <h1>Cloud Crew</h1>
    <p class="lede">A turnaround, an 8-direction walk, basic moves, emotes and expressions for the baby blue Marshmallow cloud. The mittens change shape to make gestures, and the mouth carries the expression. Other colors are optional.</p>
  </header>

  <div class="controls"><fieldset><legend>Color</legend>{SWATCHES}</fieldset></div>

  <section aria-labelledby="pickh"><h2 id="pickh">Pick up, show, keep</h2>
    <div class="sec-head"><p class="lede">The cloud turns its back, squats and picks the item up, then turns round to show it. If the user keeps it, the item goes on its head. The cloud's frames contain no item; each frame only says where the item goes, so any item works.</p>{ITEM_PICKER}</div>
    <div class="pick">
      <div class="pick-stage a-full"><div class="actor" role="img" aria-label="The full pick-up sequence"><div class="sprite"></div><div class="item"></div></div>
        <span class="roam-note">Full sequence · {FULL_SECONDS:.1f}s loop</span></div>
      <div class="sheet two">{''.join(card_groups['pickup'])}
      </div>
    </div>
  </section>

  <section aria-labelledby="turnh">
    <div class="sec-head"><h2 id="turnh">Turnaround</h2>
      <div class="speed"><span class="vh">Speed</span>
        <input type="radio" name="spd" id="spd-normal" checked><label for="spd-normal">Normal</label>
        <input type="radio" name="spd" id="spd-slow"><label for="spd-slow">Slow</label>
      </div>
    </div>
    <p class="lede">A full 360° spin through eight views. The body is built from 3D puffs and redrawn at each angle, so the shading stays consistent as it turns.</p>
    <div class="turn">
      <div class="turn-stage"><div class="actor" role="img" aria-label="Cloud turning a full circle"><div class="sprite"></div></div></div>
      <div class="views">{''.join(view_html)}</div>
    </div>
  </section>

  <section aria-labelledby="walkh">
    <h2 id="walkh">Walk in 8 directions</h2>
    <p class="lede">A 4-frame walk cycle for every direction: contact, passing, contact, passing. Legs stride along the facing direction, arms swing against them, and the body rises a pixel on each passing frame.</p>
    <div class="roam"><div class="walker"><div class="actor" role="img" aria-label="Cloud walking a loop around the stage, turning to face each direction">{WALKER}</div></div>
      <span class="roam-note">Demo loop · each leg of the path swaps in the matching direction</span></div>
    <div class="walk-grid">
      <div class="pad">{pad_html}</div>
      <div class="sheet-wrap"><table class="frames">
        <thead><tr><th scope="col">Direction</th><th scope="col">1 · contact</th><th scope="col">2 · passing</th><th scope="col">3 · contact</th><th scope="col">4 · passing</th></tr></thead>
        <tbody>{''.join(sheet_rows)}</tbody>
      </table></div>
    </div>
  </section>

  <section aria-labelledby="anims"><h2 id="anims">Basics</h2>
    <div class="sheet">{''.join(card_groups['basics'])}
    </div>
  </section>

  <section aria-labelledby="emotes"><h2 id="emotes">Gestures and emotes</h2>
    <p class="lede">Sitting and six emotes. Small symbols like hearts, notes and Zs carry part of the meaning, since the face is only a mouth.</p>
    <div class="sheet four">{''.join(card_groups['emotes'])}
    </div>
  </section>

  <section aria-labelledby="exprs"><h2 id="exprs">Expressions</h2>
    <p class="lede">Four moods told through mouth shape, posture and weather: sparkles, rain, a thunderstorm, and a cloud that slowly darkens.</p>
    <div class="sheet four">{''.join(card_groups['expressions'])}
    </div>
  </section>

  <section aria-labelledby="mitts"><h2 id="mitts">Mitten gestures</h2>
    <p class="lede">The five hand shapes the animations use, shown large. Each one is a small pixel stamp that swaps in for the round mitten.</p>
    <div class="gestures">{''.join(gest_html)}</div>
  </section>
</main>
"""
if __name__ == "__main__":   # only when run directly: importing this file writes nothing
    open("index.html", "w").write(PAGE)
    open("anim-standalone.html", "w").write(
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        + PAGE.replace("<main", "</head>\n<body>\n<main", 1) + "\n</body>\n</html>\n")
