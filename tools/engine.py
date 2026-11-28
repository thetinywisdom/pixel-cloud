"""Pixel helpers: build cloud bodies from ellipses, shade them, stamp faces, emit box-shadows."""
import math

BAYER = [[0.125, 0.625], [0.875, 0.375]]

def blob(W, H, puffs, base, tones=5,  light=(-0.5, -0.75, 0.45), sx=1.0, sy=1.0,
         ax=None, dither=False, outline="o", selout=False, bias=0.0, bands=False, thick=1, flat_bottom_tone=None):
    """puffs: (cx, cy, r). Squash/stretch scales around (ax, base). Returns grid (list of lists)."""
    ax = W / 2 if ax is None else ax
    L = math.sqrt(sum(c * c for c in light)); light = [c / L for c in light]
    puffs = [p if len(p) == 4 else (p[0], p[1], p[2], p[2]) for p in puffs]
    tp = [(ax + (cx - ax) * sx, base - (base - cy) * sy, rx * sx, ry * sy) for cx, cy, rx, ry in puffs]
    top = min(cy - ry for _, cy, _, ry in tp)
    inside = [[False] * W for _ in range(H)]
    val = [[0.0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            px, py = x + .5, y + .5
            if py > base: continue
            best = None
            for cx, cy, rx, ry in tp:
                nx, ny = (px - cx) / rx, (py - cy) / ry
                d = nx * nx + ny * ny
                if d <= 1 and (best is None or d < best[0]):
                    best = (d, nx, ny)
            if best:
                d, nx, ny = best
                nz = math.sqrt(max(0, 1 - d))
                inside[y][x] = True
                lam = (nx * light[0] + ny * light[1] + nz * light[2]) * .5 + .5
                fall = (py - top) / max(1, base - top)  # darker toward the belly
                val[y][x] = (1 - fall) if bands else max(0, min(1, lam * .75 + (1 - fall) * .35))
    g = [["."] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if not inside[y][x]: continue
            edge = any(not (0 <= x + dx < W and 0 <= y + dy < H and inside[y + dy][x + dx])
                       for t in range(1, thick + 1) for dx, dy in ((t, 0), (-t, 0), (0, t), (0, -t)))
            if edge and outline and selout:
                g[y][x] = "u" if val[y][x] >= .62 else outline; continue
            if edge and outline:
                g[y][x] = outline; continue
            v = max(0, min(1, val[y][x] + bias))
            if dither:
                lvl = int(v * (tones - 1) + BAYER[y % 2][x % 2])
            else:
                lvl = int(round(v * (tones - 1)))
            lvl = max(0, min(tones - 1, lvl))
            g[y][x] = str(tones - lvl)  # '1' = brightest
            if flat_bottom_tone and y >= base - 2:
                g[y][x] = flat_bottom_tone
    return g

def stamp(g, rows, x, y):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch != "." and 0 <= y + j < len(g) and 0 <= x + i < len(g[0]):
                g[y + j][x + i] = ch
    return g

def mirror(rows):
    return [r[::-1] for r in rows]

def show(g):
    print("\n".join("".join(r) for r in g)); print()

def shadows(g, colors):
    out = []
    for y, row in enumerate(g):
        for x, ch in enumerate(row):
            if ch in colors:
                out.append(f"{x+1}em {y+1}em var({colors[ch]})")
    return ", ".join(out) if out else "none"

def from_strings(rows):
    assert all(len(r) == len(rows[0]) for r in rows), [len(r) for r in rows]
    return [list(r) for r in rows]
