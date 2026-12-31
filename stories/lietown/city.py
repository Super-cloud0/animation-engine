"""The town where every lie adds a floor: stacks of mismatched storeys, dad's cottage, the mayor's tower."""
from math import cos, pi, sin

import numpy as np

from engine.core import V, ease, roll, rot, sat, tilt
from people import (BRICK, C, CLOTH, GLASS, GLOW, GRASS, KNIT, LEAF, MARBLE, METAL, PLAID, PLAIN, PLANK, ROAD, ROOF, blob, loft)

WALLS = (("#e9785f", BRICK), ("#f4c95d", PLANK), ("#6fb7c9", PLANK), ("#f3e6cf", PLAIN), ("#8fbf7a", PLANK), ("#d98fb0", PLAIN), ("#b7694c", BRICK), ("#7f8fd0", PLANK), ("#f09a5b", PLAIN), ("#c9d9e6", BRICK))
TRIM = ("#fff6e6", "#5b3a34", "#fff6e6", "#3f5d73", "#fff6e6")
FH = 2.7                                                      # storey height


def box(m, o, R, p, s, k, line=0.0):
    m.box(o + R @ V(*p), V(*s), k, 0, R)


def window(m, o, R, x, y, z, w, h, trim, lit=False, sill=True, flowers=False, shutters=None, seed=0):
    t = C(trim)
    box(m, o, R, (x, y, z), (w + 0.24, h + 0.24, 0.12), t)
    box(m, o, R, (x, y, z + 0.05), (w, h, 0.08), C("#ffd98a", GLOW) if lit else C("#6fb4d8", GLASS))
    box(m, o, R, (x, y, z + 0.10), (0.07, h, 0.05), t)
    box(m, o, R, (x, y + h * 0.12, z + 0.10), (w, 0.07, 0.05), t)
    if sill:
        box(m, o, R, (x, y - h / 2 - 0.12, z + 0.14), (w + 0.42, 0.12, 0.34), t)
    if shutters:
        for d in (-1, 1):
            box(m, o, R, (x + d * (w / 2 + 0.32), y, z + 0.02), (0.36, h + 0.16, 0.09), C(shutters, PLANK))
    if flowers:
        box(m, o, R, (x, y - h / 2 + 0.05, z + 0.26), (w + 0.1, 0.24, 0.26), C("#9c5a3c", PLANK))
        for i in range(6):
            u = (i + 0.5) / 6 - 0.5
            m.ball(o + R @ V(x + u * w, y - h / 2 + 0.26 + 0.05 * (i % 2), z + 0.28), (0.14, 0.13, 0.13), C("#5fa84f", LEAF), n=9, m=7)
            m.ball(o + R @ V(x + u * w, y - h / 2 + 0.36 + 0.05 * (i % 2), z + 0.34), 0.075, C(("#ff6f8f", "#ffd34f", "#ffffff")[(i + seed) % 3]), n=8, m=6)


def storey(m, o, R, w, d, i, seed, ground=False, detail=2, lit=0.0):
    """One floor; its colour, windows and trimmings come from the seed, so no two match."""
    r = np.random.default_rng((seed, i, 7))
    wall, pat = WALLS[r.integers(len(WALLS))]
    trim = TRIM[r.integers(len(TRIM))]
    h = FH
    box(m, o, R, (0, h / 2, 0), (w, h, d), C(wall, pat))
    box(m, o, R, (0, 0.05, 0), (w + 0.34, 0.24, d + 0.34), C(trim))
    if detail < 1:
        for x in np.linspace(-0.3, 0.3, 3) * w:
            for s in (-1, 1):
                box(m, o, R, (x, h * 0.55, s * d / 2), (0.9, 1.2, 0.1), C("#6fb4d8", GLASS))
        return
    for x in (-1, 1):
        for z in (-1, 1):
            box(m, o, R, (x * w / 2, h / 2, z * d / 2), (0.22, h, 0.22), C(trim))
    sh = (None, "#3f6f78", "#a8443c", None, "#4c6b3f")[r.integers(5)]
    style = r.integers(4)
    for s, F in ((0, R), (1, R @ rot(pi)), (2, R @ rot(pi / 2)), (3, R @ rot(-pi / 2))):
        W, D = (w, d) if s < 2 else (d, w)
        n = 1 if W < 3.4 else 2 if W < 5.4 or ground and s == 0 else 3
        if ground and s == 0:
            box(m, o, F, (0, 1.12, D / 2 + 0.03), (1.42, 2.3, 0.14), C(trim))
            box(m, o, F, (0, 1.05, D / 2 + 0.08), (1.12, 2.06, 0.12), C(("#a8443c", "#3f6f78", "#4c6b3f", "#5b3a74")[r.integers(4)], PLANK))
            m.ball(o + F @ V(0.4, 1.02, D / 2 + 0.18), 0.065, C("#f0bf4a", METAL), n=9, m=7)
            box(m, o, F, (0, 0.06, D / 2 + 0.5), (1.9, 0.2, 0.9), C("#cfc6bd", ROAD))
            for k in range(8):
                box(m, o, F, ((k - 3.5) * 0.27, 2.44, D / 2 + 0.42), (0.27, 0.09, 0.9), C("#fff6e6" if k % 2 else ("#d8463f", "#3f8fc0", "#3f9d6b")[seed % 3], CLOTH))
            xs = (-W * 0.33, W * 0.33)
        else:
            xs = [(j - (n - 1) / 2) * W / (n + 0.25) for j in range(n)]
        for j, x in enumerate(xs):
            window(m, o, F, x, h * 0.55, D / 2 + 0.02, 1.0, 1.25, trim, r.random() < lit, True, style == 1 and s < 2, sh if n < 3 and not ground else None, i + j)
        if style == 2 and s == 0 and not ground:                    # balcony
            box(m, o, F, (0, 0.24, D / 2 + 0.5), (min(W * 0.8, 3.4), 0.14, 0.95), C(trim))
            for j in range(9):
                x = (j / 8 - 0.5) * min(W * 0.76, 3.2)
                m.rod(o + F @ V(x, 0.28, D / 2 + 0.92), o + F @ V(x, 0.92, D / 2 + 0.92), 0.025, C("#3a3440", METAL), 0, 6)
            m.rod(o + F @ V(-min(W * 0.4, 1.68), 0.94, D / 2 + 0.92), o + F @ V(min(W * 0.4, 1.68), 0.94, D / 2 + 0.92), 0.04, C("#3a3440", METAL), 0, 7)


def gable(m, o, R, w, d, k, wall, h=1.7, over=0.45):
    a = np.arctan2(h, w / 2)
    L = np.hypot(h, w / 2) + over
    q = np.array([[(-w / 2, 0, z), (0, h, z), (w / 2, 0, z)] for z in (d / 2, -d / 2)])
    for f in (0, 1):                                                # gable walls
        tri = np.array([[q[f, 0], q[f, 2]], [q[f, 1], q[f, 1] + 1e-4]])
        nn = np.broadcast_to(R @ V(0, 0, 1 if f == 0 else -1), (2, 2, 3))
        m.add(tri @ R.T + o, wall, n=nn, uv=tri, closed=False)
    for s in (-1, 1):
        S = R @ roll(-s * a)
        c = o + R @ V(s * (w / 4 + over * 0.5 * cos(a)), h / 2 - over * 0.5 * sin(a) + 0.10, 0)
        m.box(c, V(L, 0.2, d + over * 2), k, 0, S)
        m.box(c - S @ V(0, 0.13, 0), V(L - 0.08, 0.1, d + over * 2 - 0.16), C("#fff6e6"), 0, S)
    m.rod(o + R @ V(0, h + 0.17, d / 2 + over), o + R @ V(0, h + 0.17, -d / 2 - over), 0.13, k, 0, 9)


def flatroof(m, o, R, w, d, seed):
    box(m, o, R, (0, 0.1, 0), (w + 0.4, 0.2, d + 0.4), C("#5b4a55"))
    for s, a, b in ((0, w + 0.4, d / 2), (pi / 2, d + 0.4, w / 2)):
        for q in (-1, 1):
            box(m, o, R @ rot(s), (0, 0.4, q * (b + 0.1)), (a, 0.5, 0.2), C("#fff6e6"))
    if seed % 3 == 0:                                               # water tank
        for x in (-0.5, 0.5):
            for z in (-0.5, 0.5):
                m.rod(o + R @ V(x + w * 0.2, 0.2, z), o + R @ V(x + w * 0.2, 1.1, z), 0.06, C("#5b3a34"), 0, 7)
        m.shape(o + R @ V(w * 0.2, 1.1, 0), [0.01, 0.8, 0.8, 0.86, 0.02], [0, 0, 1.2, 1.2, 1.9], C("#a8683f", PLANK), 0, R, 21)
    elif seed % 3 == 1:
        m.rod(o + R @ V(-w * 0.25, 0.2, 0), o + R @ V(-w * 0.25, 2.6, 0), 0.04, C("#3a3440", METAL), 0, 7)
        for y in (1.4, 1.9, 2.4):
            m.rod(o + R @ V(-w * 0.25 - 0.45, y, 0), o + R @ V(-w * 0.25 + 0.45, y, 0), 0.03, C("#3a3440", METAL), 0, 6)


def stack(m, o, floors, seed, w=5.2, d=5.0, yaw=0.0, wobble=1.0, grow=1.0, t=0.0, lit=0.05, detail=2, shake=0.0):
    """A liar's house. The last storey is scaled by grow (0..1) while it pops out."""
    p = np.asarray(o, float).copy()
    r = np.random.default_rng((seed, 99))
    R = rot(yaw)
    lean = 0.0
    for i in range(floors):
        g = grow if i == floors - 1 else 1.0
        jig = shake * sin(t * 43 + i * 1.7) * (i + 1) / floors
        tw, dx, sc = (0, 0, 1) if i == 0 else (r.uniform(-0.10, 0.10) * wobble, r.uniform(-0.28, 0.28) * wobble, r.uniform(0.86, 1.06))
        F = R @ rot(tw) @ roll(lean + jig * 0.05)
        q = p + R @ V(dx + jig * 0.12, 0, 0)
        n = len(m.v)
        storey(m, q, F, w * sc, d * sc, i, seed, i == 0, detail, lit)
        if g != 1:
            for a in m.v[n:]:
                a[:, 1] = p[1] + (a[:, 1] - p[1]) * g
                a[:, [0, 2]] = q[[0, 2]] + (a[:, [0, 2]] - q[[0, 2]]) * (0.7 + 0.3 * g)
        p[1] += FH * g
        top = (q + V(0, FH * g, 0), F, w * sc, d * sc)
    if seed % 2:
        gable(m, *top, C(("#c4483c", "#3f6f8f", "#5b8f5a", "#8f4a6b")[seed % 4], ROOF), C("#f3e6cf"))
    else:
        flatroof(m, *top, seed)
    return p


def cottage(m, o, yaw=0.0, lit=True, part="all"):
    """Dad's house: one honest storey, patched but loved."""
    R = rot(yaw)
    b = lambda p, s, k: box(m, o, R, p, s, k)
    if part == "roof":
        return cottage_roof(m, o, R, lit)
    b((0, 1.35, 0), (6.0, 2.7, 4.8), C("#f7e7c6", PLANK)); b((0, 0.12, 0), (6.3, 0.34, 5.1), C("#a89a92", BRICK))
    for x in (-3, 3):
        for z in (-2.4, 2.4):
            b((x, 1.4, z), (0.24, 2.8, 0.24), C("#8a5a3c", PLANK))
    window(m, o, R, -1.75, 1.55, 2.42, 1.25, 1.2, "#8a5a3c", lit, True, True, "#5b9aa8", 1)
    window(m, o, R, 1.85, 1.55, 2.42, 1.25, 1.2, "#8a5a3c", lit, True, True, "#5b9aa8", 2)
    for s in (-1, 1):
        window(m, o, R @ rot(s * pi / 2), 0, 1.55, 3.02, 1.2, 1.2, "#8a5a3c", lit)
    b((0.05, 1.2, 2.44), (1.36, 2.3, 0.14), C("#8a5a3c", PLANK)); b((0.05, 1.14, 2.5), (1.06, 2.06, 0.12), C("#d8593f", PLANK))
    m.ball(o + R @ V(0.42, 1.1, 2.6), 0.065, C("#f0bf4a", METAL), n=9, m=7)
    b((0.05, 1.75, 2.58), (0.5, 0.42, 0.05), C("#ffd98a", GLOW))
    b((0.05, 0.12, 3.1), (2.0, 0.22, 1.2), C("#a8683f", PLANK)); b((0.05, 0.04, 3.85), (1.6, 0.12, 0.5), C("#a8683f", PLANK))
    for d in (-1, 1):
        m.rod(o + R @ V(0.05 + d * 0.92, 0.2, 3.6), o + R @ V(0.05 + d * 0.92, 2.55, 3.6), 0.075, C("#fff6e6"), 0, 9)
    m.box(o + R @ V(0.05, 2.72, 3.15), V(2.5, 0.14, 1.7), C("#c4483c", ROOF), 0, R @ tilt(0.22))
    if part == "all":
        cottage_roof(m, o, R, lit)
    # garden: fence, path, letterbox, bushes, bench
    for x in np.linspace(-4.6, 4.6, 24):
        if abs(x - 0.05) < 0.85:
            continue
        m.box(o + R @ V(x, 0.42, 6.2), V(0.24, 0.84, 0.07), C("#fffaf0", PLANK), 0, R)
        m.box(o + R @ V(x, 0.84, 6.2), V(0.17, 0.17, 0.07), C("#fffaf0", PLANK), 0, R @ roll(pi / 4))
    for s in (-1, 1):
        for y in (0.28, 0.62):
            b((s * 2.72 + 0.05 * (s < 0), y, 6.15), (3.75, 0.09, 0.05), C("#fffaf0", PLANK))
    for i in range(4):
        m.shape(o + R @ V(0.05 + 0.1 * (-1) ** i, 0.0, 4.45 + i * 0.62), [0.44, 0.4, 0.01], [0, 0.06, 0.07], C("#cfc6bd", ROAD), 0, R, 13)
    for x, z, s in ((-2.6, 3.0, 0.55), (-1.6, 2.95, 0.42), (2.0, 2.95, 0.46), (2.9, 3.0, 0.58)):
        for j in range(5):
            m.ball(o + R @ V(x + 0.28 * cos(j * 1.3), 0.24 + 0.13 * (j % 2), z + 0.2 * sin(j * 1.3)), s * 0.55, C("#5fa84f", LEAF), n=11, m=8)
        for j in range(5):
            m.ball(o + R @ V(x + 0.36 * cos(j * 1.3 + .4), 0.42 + 0.12 * (j % 2), z + 0.2 + 0.14 * sin(j * 1.9)), 0.075, C(("#ff6f8f", "#ffd34f", "#ffffff")[j % 3]), n=8, m=6)
    m.rod(o + R @ V(1.35, 0, 6.45), o + R @ V(1.35, 0.95, 6.45), 0.05, C("#8a5a3c"), 0, 8)
    loft(m, o + R @ V(1.35, 0.95, 6.45), R, [(0, 0.17, 0.27), (0.2, 0.17, 0.27), (0.34, 0.1, 0.26)], C("#d8593f", METAL), 3, 21, 0.015, 6)


def cottage_roof(m, o, R, lit=True):
    gable(m, o + V(0, 2.7, 0), R, 6.0, 4.8, C("#c4483c", ROOF), C("#f7e7c6", PLANK), 1.75, 0.55)
    window(m, o, R, 0, 3.45, 2.42, 0.62, 0.62, "#8a5a3c", lit, False)
    P1 = o + R @ V(1.7, 3.45, -0.4)
    m.box(P1, V(0.75, 2.1, 0.75), C("#b7694c", BRICK), 0, R); m.box(P1 + V(0, 1.1, 0), V(0.95, 0.2, 0.95), C("#8a4a3a"), 0, R)
    # a neat patch on the roof
    m.box(o + R @ V(-1.75, 3.62, 1.1), V(0.9, 0.08, 0.8), C("#6f9fb0", PLANK), 0, R @ roll(0.528) @ rot(0.12))


def mayor_tower(m, o, floors, yaw=0.0, crown=True, sway=0.0):
    """Marble, gold and red carpet, straight up through the clouds."""
    R = rot(yaw)
    b = lambda p, s, k: box(m, o, R, p, s, k)
    W, G, X = C("#f6efe6", MARBLE), C("#f0bf4a", METAL), C("#4a86c9", GLASS)
    for i, s in enumerate((11.5, 10.7, 9.9)):
        b((0, 0.14 + i * 0.26, 0.4), (s, 0.28, s), W)
    b((0, 3.3, 0), (8.6, 5.4, 8.0), W)
    for x in (-3.3, -1.7, 1.7, 3.3):
        m.shape(o + R @ V(x, 0.8, 4.4), [0.44, 0.44, 0.33, 0.29, 0.29, 0.42, 0.46], [0, 0.18, 0.28, 2.4, 4.2, 4.42, 4.7], W, 0, R, 23)
        m.shape(o + R @ V(x, 0.8, 4.4), [0.35, 0.37, 0.35], [4.05, 4.12, 4.2], G, 0, R, 23)
    b((0, 5.75, 4.3), (8.4, 0.55, 1.5), W); b((0, 6.06, 4.3), (8.7, 0.14, 1.7), G)
    b((0, 2.2, 4.03), (2.3, 3.3, 0.14), G); b((0, 2.1, 4.08), (1.95, 3.0, 0.14), C("#7a1f2c", PLANK)); b((0, 2.1, 4.16), (0.05, 3.0, 0.04), G)
    for d in (-1, 1):
        m.rod(o + R @ V(d * 0.22, 1.9, 4.24), o + R @ V(d * 0.22, 2.6, 4.24), 0.045, G, 0, 8)
        window(m, o, R, d * 2.5, 2.9, 4.02, 0.85, 2.0, "#f0bf4a", False, False)
    b((0, 0.90, 4.75), (1.9, 0.05, 1.3), C("#c22233", CLOTH))
    for i in range(3):
        b((0, 0.31 + 0.26 * i, 6.18 - i * 0.4), (1.9, 0.05, 0.75), C("#c22233", CLOTH))
    b((0, 0.05, 9.2), (1.9, 0.05, 5.4), C("#c22233", CLOTH))
    y = 6.0
    for i in range(floors):
        u = i / max(floors, 24)
        s = 7.4 - 2.6 * min(1, u) - (0.5 if i % 6 > 2 else 0)
        q = o + V(sway * (i / 24) ** 2, 0, 0)
        B = lambda p, z, k, F=R: m.box(q + F @ V(*p), V(*z), k, 0, F)
        B((0, y + FH / 2, 0), (s, FH, s), W); B((0, y + 0.1, 0), (s + 0.3, 0.2, s + 0.3), G if i % 6 == 0 else W)
        for F in (R, R @ rot(pi / 2), R @ rot(-pi / 2), R @ rot(pi)):
            for x in (-0.31, 0, 0.31):
                B((x * s, y + FH * 0.54, s / 2 + 0.02), (s * 0.23, FH * 0.66, 0.1), X, F)
                B((x * s, y + FH * 0.90, s / 2 + 0.05), (s * 0.27, 0.12, 0.16), G, F)
        y += FH
    if crown:
        q = o + V(sway * (floors / 24) ** 2, y, 0)
        m.shape(q, [3.0, 3.0, 2.5, 2.3], [0, 0.4, 0.5, 1.6], W, 0, R, 41)
        m.shape(q, 2.35 * np.cos(np.linspace(0, pi / 2, 12)) + 0.02, 1.6 + 2.6 * np.sin(np.linspace(0, pi / 2, 12)), G, 0, R, 41)
        m.rod(q + V(0, 4.1, 0), q + V(0, 7.4, 0), 0.07, G, 0, 9)
        m.ball(q + V(0, 7.4, 0), 0.2, G)
    return y


def tree(m, o, h=3.4, seed=0, c="#6db35a"):
    r = np.random.default_rng((seed, 5))
    m.shape(o, [0.26, 0.17, 0.13, 0.12], [0, 0.25, h * 0.4, h * 0.62], C("#8a5a3c", PLANK), 0, np.eye(3), 11)
    for i in range(9):
        a = i * 2.4
        q = V(0.62 * cos(a) * (0.4 + 0.6 * (i % 3) / 2), h * (0.62 + 0.042 * i), 0.62 * sin(a) * (0.4 + 0.6 * (i % 3) / 2)) * V(h / 3.4, 1, h / 3.4)
        m.ball(o + q, r.uniform(0.55, 0.75) * h / 3.4, C(c, LEAF), n=15, m=11)


def lamp(m, o, lit=False):
    k = C("#35404f", METAL)
    m.shape(o, [0.2, 0.16, 0.07, 0.055, 0.055], [0, 0.18, 0.3, 0.5, 3.5], k, 0, np.eye(3), 13)
    m.shape(o, [0.05, 0.2, 0.24, 0.05], [3.5, 3.58, 4.0, 4.05], C("#ffe2a0", GLOW), 0, np.eye(3), 13)
    m.shape(o, [0.3, 0.2, 0.03], [4.02, 4.14, 4.36], k, 0, np.eye(3), 13)


def car(m, o, yaw=0.0, c="#d8463f", roll_=0.0):
    R = rot(yaw)
    k = C(c, METAL)
    loft(m, o + V(0, 0.32, 0), R, [(0, 0.78, 1.65), (0.2, 0.85, 1.8), (0.5, 0.82, 1.74), (0.62, 0.72, 1.55)], C(c), 3.6, 45, 0.025, 10)
    loft(m, o + V(0, 0.92, 0), R, [(0, 0.72, 1.02, -0.1), (0.38, 0.62, 0.78, -0.12), (0.5, 0.5, 0.62, -0.12)], C("#6fb4d8", GLASS), 3.4, 41, 0.022, 8)
    loft(m, o + V(0, 1.36, 0), R, [(0, 0.62, 0.78, -0.12), (0.1, 0.52, 0.66, -0.12)], C(c), 3.4, 41, 0.02, 4)
    for x in (-0.78, 0.78):
        for z in (-1.05, 1.05):
            m.shape(o + R @ V(x, 0.34, z), [0.02, 0.34, 0.34, 0.02], [-0.12, -0.12, 0.12, 0.12], C("#2a2530"), 0, R @ roll(pi / 2), 21)
            m.shape(o + R @ V(x, 0.34, z), [0.02, 0.18, 0.18, 0.02], [-0.14, -0.14, 0.14, 0.14], C("#e9e4dc", METAL), 0, R @ roll(pi / 2), 15)
        m.ball(o + R @ V(x * 0.68, 0.68, 1.74), (0.15, 0.13, 0.07), C("#ffe9b0", GLOW), 0, R, 11, 8)
        m.ball(o + R @ V(x * 0.68, 0.68, -1.74), (0.13, 0.1, 0.06), C("#d8232f"), 0, R, 11, 8)
    m.box(o + R @ V(0, 0.45, 1.78), V(1.3, 0.16, 0.14), C("#e9e4dc", METAL), 0, R); m.box(o + R @ V(0, 0.45, -1.78), V(1.3, 0.16, 0.14), C("#e9e4dc", METAL), 0, R)


def bench(m, o, yaw=0.0):
    R = rot(yaw)
    for i in range(3):
        m.box(o + R @ V(0, 0.5, -0.18 + 0.18 * i), V(1.7, 0.07, 0.15), C("#b8743f", PLANK), 0, R)
        m.box(o + R @ V(0, 0.72 + 0.18 * i, -0.33 - 0.03 * i), V(1.7, 0.14, 0.06), C("#b8743f", PLANK), 0, R)
    for x in (-0.7, 0.7):
        m.box(o + R @ V(x, 0.25, 0), V(0.09, 0.5, 0.5), C("#35404f", METAL), 0, R)


def cloud(m, o, s=1.0, seed=0):
    r = np.random.default_rng((seed, 3))
    for i in range(7):
        x = (i - 3) * 0.75
        m.ball(o + V(x, 0.35 * cos(x * 0.6) + r.uniform(-.1, .1), r.uniform(-.4, .4)) * s, V(0.95, 0.68, 0.8) * s * (1.15 - 0.09 * abs(i - 3) ** 1.3), C("#ffffff", GLOW), n=17, m=11)


HOME = V(0, 0, -9)
HALL = V(0, 0, 46)                                             # the mayor faces dad's house across the square


def ground(m):
    y = lambda x, z, w, d, h, k: m.box(V(x, h / 2 - 0.2, z), V(w, h + 0.4 - 0.2, d), k)
    m.box(V(0, -0.32, 0), V(420, 0.4, 420), C("#8cc56a", GRASS))
    m.box(V(0, -0.14, 1.6), V(420, 0.14, 7.2), C("#6a6875", ROAD))                   # street along x
    for z in (-3.35, 6.55):
        m.box(V(0, -0.06, z), V(420, 0.2, 2.6), C("#d9cfc2", ROAD)); m.box(V(0, -0.05, z + (1.38 if z < 0 else -1.38)), V(420, 0.24, 0.16), C("#f3ead8", ROAD))
        for i in range(-34, 35):
            m.box(V(i * 2.0, 0.045, z), V(0.05, 0.01, 2.5), C("#b9ada0"))
    for i in range(-26, 27):
        if abs(i * 3) > 5:
            m.box(V(i * 3.0, -0.066, 1.6), V(1.5, 0.02, 0.16), C("#fdf3d8"))
    for i in range(8):
        m.box(V(0, -0.066, -1.45 + i * 0.87), V(3.0, 0.02, 0.45), C("#fdfaf2"))      # crossing
    m.box(V(0, -0.1, 27), V(17, 0.2, 40), C("#e3d8c8", ROAD))                          # square in front of the hall
    for i in range(-4, 5):
        for j in range(19):
            if (i + j) % 2:
                m.box(V(i * 1.9, 0.004, 9 + j * 1.9), V(1.88, 0.01, 1.88), C("#d3c4b2", ROAD))


def town(m, home=True, hall=26, skip=()):
    ground(m)
    if home:
        cottage(m, HOME)
    tall = (5, 8, 4, 11, 6, 9, 3, 12, 7, 5)
    for s in (-1, 1):
        for i in range(6):                                         # dad's side of the street
            if (s, i) not in skip:
                stack(m, V(s * (8.6 + i * 7.0), 0, -8.2 - (i % 2) * 0.8), tall[(i + (s > 0) * 3) % 10], 11 + i * 2 + (s > 0) * 7 + i, 5.4, 5.2)
        for i in range(5):                                         # opposite side
            stack(m, V(s * (13.4 + i * 7.2), 0, 11.6 + (i % 2)), tall[(i * 3 + 2 + (s > 0)) % 10], 40 + i * 3 + (s > 0), 5.4, 5.2, pi)
        for i in range(4):                                         # along the square, facing it
            stack(m, V(s * 13.0, 0, 19.5 + i * 7.0), tall[(i * 2 + 5 + (s > 0)) % 10] , 70 + i * 3 + (s > 0) * 2, 5.2, 5.2, -s * pi / 2)
        for i in range(9):                                         # skyline behind
            stack(m, V(s * (4.5 + i * 7.5), 0, -21 - (i % 3) * 3), tall[(i * 7 + 3) % 10] + 6, 100 + i * 2 + (s > 0), 6, 6, 0, 1.0, detail=0)
            stack(m, V(s * (18 + i * 7.5), 0, 58 + (i % 3) * 4), tall[(i * 3 + 1) % 10] + 7, 130 + i * 2 + (s > 0), 6, 6, pi, 1.0, detail=0)
        for i in range(8):
            lamp(m, V(s * (5.2 + i * 7.0), 0.04, -2.35)); lamp(m, V(s * (9.5 + i * 7.0), 0.04, 5.6))
            if (s, i) not in skip:
                tree(m, V(s * (5.0 + i * 7.0 + 3.4), 0.04, -3.9), 3.1 + (i % 3) * 0.4, i + (s > 0) * 9, ("#6db35a", "#8cc152", "#5aa36b")[i % 3])
        for i in range(5):
            tree(m, V(s * 7.6, 0, 12 + i * 6.2), 3.6, 30 + i, "#f29fb5" if i % 2 else "#6db35a"); lamp(m, V(s * 6.4, 0, 15 + i * 6.2)); bench(m, V(s * 7.2, 0, 9.4 + i * 6.2 + 5.4), -s * pi / 2)
        tree(m, HOME + V(s * 4.0, 0, 2.2), 3.0, 60 + s, "#f29fb5" if s > 0 else "#6db35a")
    mayor_tower(m, HALL, hall, pi, crown=hall > 0)
    # fountain
    F = V(0, 0, 21)
    m.shape(F, [2.6, 2.7, 2.7, 2.35, 2.3], [0, 0.1, 0.62, 0.62, 0.35], C("#f6efe6", MARBLE), 0, np.eye(3), 41); m.shape(F, [2.32, 0.01], [0.46, 0.47], C("#57b7e0", GLASS), 0, np.eye(3), 41)
    m.shape(F, [0.5, 0.3, 0.22, 0.3, 1.15, 1.2, 1.0, 0.2, 0.14, 0.3, 0.02], [0.3, 0.6, 1.3, 1.55, 1.8, 1.9, 1.82, 1.85, 2.3, 2.5, 2.8], C("#f0bf4a", METAL), 0, np.eye(3), 33)
    for i, (x, z, c, yw) in enumerate(((-12, 3.3, "#3f9fcf", pi / 2), (16, -0.1, "#f2c84b", -pi / 2), (-26, -0.1, "#d8463f", -pi / 2), (31, 3.3, "#53b27a", pi / 2))):
        car(m, V(x, -0.07, z), yw, c)
    for i, (x, y, z, s) in enumerate(((-30, 62, -46, 5), (34, 74, -60, 6), (9, 70, 52, 3.2), (-11, 58, 40, 2.8), (52, 66, 30, 5), (-60, 80, 20, 6))):
        cloud(m, V(x, y, z), s, i)
