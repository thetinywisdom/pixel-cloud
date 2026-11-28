import contextlib, io, sys
with contextlib.redirect_stdout(io.StringIO()):
    import tinyanim as T, anim as A
from PIL import Image, ImageDraw, ImageFont
from build import MM
BB = next(c for c in MM if c[0] == "babyblue"); hx = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
PAL = {"--t1": hx(BB[2]), "--t2": hx(BB[3]), "--t3": hx(BB[4]), "--k": hx(BB[5]), "--limb": hx(BB[6])}
PAL.update({k: hx(v) for k, v in A.FX_COLORS.items()})
def img(M, g):
    im = Image.new("RGB", (M.W, M.H), (207, 200, 182)); px = im.load()
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch in M.COLORS: px[x, y] = PAL[M.COLORS[ch]]
    return im
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
def sheet(M, S, out):
    M.ITEM = "pebble"
    rows = [("take-item", [M.pose(k) for _, k in A.TAKE_STEPS]), ("put-down", [M.pose(k) for _, k in A.PUTDOWN_STEPS])]
    for t, n in ((0, "down"), (45, "down-right"), (90, "right"), (180, "up"), (270, "left")):
        rows.append((f"carry-walk-{n}", [M.walk_pose(t, p, head=True) for p in range(4)]))
    rows.append(("carry-face", [M.compose_turn(t, head=True) for t, _ in A.VIEWS]))
    rows.append(("thumb", [M.pose(k) for _, k in A.ANIMS[5][4]]))
    M.ITEM = None
    cols = max(len(f) for _, f in rows); LW = 130
    sh = Image.new("RGB", (LW + cols * (M.W * S + 4), len(rows) * (M.H * S + 4)), (246, 244, 240)); dr = ImageDraw.Draw(sh)
    for j, (n, fr) in enumerate(rows):
        dr.text((4, j * (M.H * S + 4) + 6), n, fill=(30, 30, 40), font=font)
        for i, g in enumerate(fr): sh.paste(img(M, g).resize((M.W * S, M.H * S), Image.NEAREST), (LW + i * (M.W * S + 4), j * (M.H * S + 4)))
    sh.save(out); print(out, sh.size)
S = "/tmp/claude-0/-home-user/8bdccaa5-0b5e-5204-9d15-757b111f2cbb/scratchpad/"
sheet(T, 3, S + "new-tiny.png"); sheet(A, 2, S + "new-default.png")
