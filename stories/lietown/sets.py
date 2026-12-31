"""Things that move or grow, and the interiors."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np

import city
from city import FH, HALL, HOME, box, window
from engine.core import Mesh, V, ease, roll, rot, sat, tilt
from people import (BRICK, C, CLOTH, GLASS, GLOW, GRASS, KNIT, LEAF, MARBLE, METAL, NOTE, PLAID, PLAIN, PLANK, ROAD, ROOF, SCREEN, SKIN, blob, loft)

I3 = np.eye(3)


# ---------------- baked pieces ----------------
def bake(fn):
    m = Mesh()
    m.eye = V(0, 0, 9)
    fn(m)
    return m.pack()


def stamp(m, b, off=(0, 0, 0), R=None, pivot=(0, 0, 0), scale=None):
    v = b[0].copy()
    if scale is not None:
        v[:, :3] = (v[:, :3] - pivot) * scale + pivot
    if R is not None:
        v[:, :3] = (v[:, :3] - pivot) @ R.T + pivot
        v[:, 3:6] = v[:, 3:6] @ R.T
    v[:, :3] += np.asarray(off, "f4")
    m.v.append(v)
    m.i.append(b[1] + m.count)
    m.count += len(v)


@lru_cache(None)
def floor_(seed, i, w, d, detail, lit):
    r = np.random.default_rng((seed, i, 31))
    F = rot(r.uniform(-.09, .09))
    return bake(lambda m: city.storey(m, V(r.uniform(-.24, .24), 0, r.uniform(-.1, .1)), F, w * r.uniform(.90, 1.04), d * r.uniform(.94, 1.04), i, seed, False, detail, lit))


squash = lambda g: V(.72 + .28 * g + .16 * sin(pi * g), g, .72 + .28 * g + .16 * sin(pi * g))


def pile(m, o, n, seed, w, d, lit=.12, first=0, t=0.0, shake=0.0, near=14):
    """n floors (a float: the last one is popping out) standing on o. Returns the roof height."""
    y = o[1]
    k = int(np.ceil(n))
    for i in range(k):
        g = min(1.0, n - i)
        g = g if g >= 1 else ease(0, 1, g)
        j = shake * .10 * sin(t * 47 + i * 1.9)
        stamp(m, floor_(seed, i + first, w, d, 2 if i < near or i > k - 3 else 0, lit), (o[0] + j, y, o[2]), scale=None if g >= 1 else squash(g))
        y += FH * g
    return y


BODY = lru_cache(None)(lambda: bake(lambda m: city.cottage(m, V(0, 0, 0), part="body")))
TOP = lru_cache(None)(lambda: bake(lambda m: city.cottage_roof(m, V(0, 0, 0), I3)))


def home(m, t, n=0.0, shake=0.0, hop=0.0):
    """Dad's house with n extra floors between the walls and the red roof."""
    j = shake * .07 * sin(t * 51)
    stamp(m, BODY(), HOME + V(j, 0, 0), roll(.012 * shake * sin(t * 44)), (0, 0, 0))
    y = pile(m, HOME + V(0, 2.7, 0), n, 8, 6.0, 4.8, .3, 1, t, shake, 10) - 2.7 if n > 0 else 0
    stamp(m, TOP(), HOME + V(j * 1.5, y + hop, 0), roll(.02 * shake * sin(t * 39 + 1)), (0, 2.7, 0))
    return y


GABLE = lru_cache(None)(lambda: bake(lambda m: city.gable(m, V(0, 0, 0), I3, 5.2, 5.0, C("#3f6f8f", ROOF), C("#f3e6cf"))))
LIAR = V(-8.6, 0, -8.2)


def liar(m, t, n):
    y = pile(m, LIAR, 1, 21, 5.2, 5.0, .1) if False else 0
    stamp(m, bake_ground(), LIAR)
    y = pile(m, LIAR + V(0, FH, 0), n - 1, 21, 5.2, 5.0, .10, 1, t, 0, 9)
    stamp(m, GABLE(), (LIAR[0], y, LIAR[2]))
    return y


@lru_cache(None)
def bake_ground():
    return bake(lambda m: city.storey(m, V(0, 0, 0), I3, 5.2, 5.0, 0, 21, True, 2, .1))


@lru_cache(None)
def tfloor(i):
    def f(m):
        u = i / 62
        s = 7.4 - 2.6 * min(1, u) - (.5 if i % 6 > 2 else 0)
        W, G, X = C("#f6efe6", MARBLE), C("#f0bf4a", METAL), C("#4a86c9", GLASS)
        box(m, V(0, 0, 0), I3, (0, FH / 2, 0), (s, FH, s), W); box(m, V(0, 0, 0), I3, (0, .1, 0), (s + .3, .2, s + .3), G if i % 6 == 0 else W)
        for x in (-.36, -.12, .12, .36):
            box(m, V(0, 0, 0), I3, (x * s, -.05, 0), (.22, .12, s * .96), C("#8a7f8f")); box(m, V(0, 0, 0), I3, (0, -.03, x * s), (s * .96, .08, .22), C("#a59aa8"))
        box(m, V(0, 0, 0), I3, (0, .02, 0), (s * .94, .03, s * .94), C("#d8b27a", PLANK))
        for a in (0, pi / 2, -pi / 2, pi):
            F = rot(a)
            for x in (-.31, 0, .31):
                box(m, V(0, 0, 0), F, (x * s, FH * .54, s / 2 + .02), (s * .23, FH * .66, .1), X); box(m, V(0, 0, 0), F, (x * s, FH * .90, s / 2 + .05), (s * .27, .12, .16), G)
    return bake(f)


@lru_cache(None)
def crown():
    def f(m):
        W, G = C("#f6efe6", MARBLE), C("#f0bf4a", METAL)
        a = np.linspace(0, pi / 2, 12)
        m.shape(V(0, 0, 0), [3.0, 3.0, 2.5, 2.3], [0, .4, .5, 1.6], W, 0, I3, 41); m.shape(V(0, 0, 0), 2.35 * np.cos(a) + .02, 1.6 + 2.6 * np.sin(a), G, 0, I3, 41)
        m.rod(V(0, 4.1, 0), V(0, 7.4, 0), .07, G, 0, 9); m.ball(V(0, 7.4, 0), .2, G)
    return bake(f)


def tower(m, t, n, bend=0.0, fall=0.0, shake=0.0):
    """The mayor's tower: grows, then bends backwards and comes apart floor by floor."""
    q = HALL + V(0, 6.0, 0)
    k = int(np.ceil(n))
    R, r = I3, np.random.default_rng(5)
    th = 0.0
    for i in range(k + 1):
        g = min(1.0, n - i) if i < k else 1.0
        off, W = V(0, 0, 0), R
        a, b, c = r.uniform(-1, 1, 3)
        if fall > 0:
            u = max(0.0, fall - .030 * i)
            off = V(a * 7 * u, -min(9.8 * u * u * 1.1, max(0, q[1] - 1.5)), 9 * u + 2.5 * b * u)
            W = tilt(1.2 * u * (1 + .5 * c)) @ roll(1.1 * a * u) @ R
        p = q + off + V(shake * .10 * sin(t * 45 + i), 0, 0)
        stamp(m, tfloor(i) if i < k else crown(), p, W, scale=None if g >= 1 else squash(g))
        th = bend * (i / max(k, 1)) ** 1.1
        R = tilt(th) @ roll(.35 * bend * sin(i * .21))
        q = q + R @ V(0, FH * g, 0)
    return q


def dust(m, o, age, size, n=60, seed=1, warm=True):
    if not 0 <= age < 1:
        return
    r = np.random.default_rng(seed)
    a = r.uniform(0, 2 * pi, n)
    q = r.uniform(.25, 1, n)
    e = 1 - (1 - age) ** 2.4
    m.air.emit(np.stack((o[0] + size * q * e * np.cos(a), o[1] + size * .38 * e * r.uniform(.1, 1, n), o[2] + size * q * e * np.sin(a) * .8), 1), size * (.10 + .20 * e) * r.uniform(.6, 1.2, n), .55 * (1 - age) ** 1.2, 1, r.uniform(0, 1, n))


def crackline(m, t, u):
    """Zig-zag crack climbing the front of the hall."""
    r = np.random.default_rng(12)
    for s in (-1, 1):
        p = HALL + V(s * 1.5, .9, -4.07)
        n = int(26 * u)
        for i in range(n):
            q = p + V(r.uniform(-.55, .55), r.uniform(.25, .5), 0)
            m.rod(p, q, .055 * (1 - i / 40), C("#2a2030"), 0, 6)
            p = q


# ---------------- interiors ----------------
K = V(300, 0, 0)                                              # kitchen
AT = V(360, 0, 0)                                             # attic
ST = V(420, 0, 0)                                             # stairs


def chair(m, o, yaw):
    R = rot(yaw)
    w = C("#b8743f", PLANK)
    box(m, o, R, (0, .54, 0), (.92, .10, .86), w); box(m, o, R, (0, 1.42, -.40), (.92, .22, .08), w); box(m, o, R, (0, 1.05, -.40), (.92, .14, .07), w)
    for x in (-.4, .4):
        box(m, o, R, (x, .27, .36), (.09, .54, .09), w); box(m, o, R, (x, .76, -.40), (.09, 1.52, .09), w)


def frame(m, o, R, w, h, art):
    box(m, o, R, (0, 0, 0), (w, h, .08), C("#8a5a3c", PLANK)); box(m, o, R, (0, 0, .045), (w - .14, h - .14, .03), C("#fbf1dc"))
    if art == "us":
        for x, s, k in ((-.13, 1.0, "#e9b48c"), (.15, .62, "#f6cfae")):
            box(m, o, R, (x, -.16 + .05 * s, .065), (.20 * s, .22 * s, .02), C("#b8443a" if x < 0 else "#26242f")); box(m, o, R, (x, .05 * s - .04, .067), (.15 * s, .15 * s, .02), C(k))
            box(m, o, R, (x, .13 * s - .04, .07), (.17 * s, .05 * s, .02), C("#6b4a35" if x < 0 else "#f4f4fa"))
    else:
        box(m, o, R, (0, -.08, .065), (w - .2, .2, .02), C("#7fbf6a")); box(m, o, R, (0, .08, .063), (w - .2, .2, .02), C("#8fd0ee")); m.ball(o + R @ V(.12, .10, .07), (.05, .05, .02), C("#ffd34f", GLOW), n=11, m=7)


def kitchen(m):
    b = lambda p, s, k, R=I3: box(m, K, R, p, s, k)
    for i in range(9):
        b((0, -.06, -3.2 + i * .9), (11, .12, .88), C("#d8a066" if i % 2 else "#cc9258", PLANK))
    w = C("#f6dfae", PLAIN)
    b((-3.55, 2.3, -3.65), (3.9, 4.8, .2), w); b((3.55, 2.3, -3.65), (3.9, 4.8, .2), w); b((0, .75, -3.65), (3.4, 1.7, .2), w); b((0, 4.2, -3.65), (3.4, 1.2, .2), w)
    b((-5.5, 2.3, 0), (.2, 4.8, 7.4), C("#efcf98", PLAIN)); b((5.5, 2.3, 0), (.2, 4.8, 7.4), C("#efcf98", PLAIN)); b((0, 4.75, 0), (11.2, .16, 7.6), C("#fff6e6", PLANK))
    for x in (-3.6, 3.6):
        b((x, .55, -3.52), (3.8, 1.1, .08), C("#7fb0a8", PLANK)); b((x, 1.13, -3.48), (3.8, .08, .16), C("#fff6e6"))
    for s in (-1, 1):
        b((s * 5.37, .55, 0), (.08, 1.1, 7.2), C("#7fb0a8", PLANK)); b((s * 5.33, 1.13, 0), (.16, .08, 7.2), C("#fff6e6"))
    window(m, K, I3, 0, 2.6, -3.6, 2.7, 1.8, "#fff6e6", False, True, True, None, 1)
    for s in (-1, 1):                                                  # curtains
        for i in range(4):
            b((s * (1.36 + .13 * i), 2.62, -3.38), (.12, 2.25, .10 + .04 * (i % 2)), C("#e0605a" if i % 2 else "#e97a70", CLOTH))
    m.rod(K + V(-2.0, 3.82, -3.36), K + V(2.0, 3.82, -3.36), .04, C("#8a5a3c"), 0, 8)
    # stove, fridge, cupboards
    b((3.2, .62, -3.05), (1.35, 1.24, 1.0), C("#f3efe8", METAL)); b((3.2, .55, -2.54), (1.0, .66, .04), C("#2a2530", GLASS)); b((3.2, 1.27, -3.05), (1.38, .06, 1.04), C("#35333f", METAL))
    m.shape(K + V(3.0, 1.30, -3.0), [.01, .30, .32, .32, .34, .30], [0, 0, .04, .40, .42, .42], C("#d8463f", METAL), 0, I3, 27); m.shape(K + V(3.0, 1.70, -3.0), [.30, .02], [0, .06], C("#d8463f", METAL), 0, I3, 27); m.ball(K + V(3.0, 1.80, -3.0), .05, C("#2a2530"))
    b((4.6, 1.35, -2.95), (1.15, 2.7, 1.1), C("#8fc9d8", METAL)); b((4.6, 1.75, -2.38), (1.1, .03, .03), C("#5b8f9c")); b((4.18, 2.1, -2.36), (.06, .5, .06), C("#e9e4dc", METAL)); b((4.18, 1.3, -2.36), (.06, .5, .06), C("#e9e4dc", METAL))
    b((-3.6, .62, -3.05), (2.9, 1.24, 1.0), C("#fff6e6", PLANK)); b((-3.6, 1.28, -3.03), (3.0, .10, 1.12), C("#b8743f", PLANK))
    for x in (-4.5, -3.6, -2.7):
        b((x, .62, -2.53), (.82, .96, .05), C("#f3e3c4", PLANK)); m.ball(K + V(x + .28, .75, -2.48), .04, C("#f0bf4a", METAL), n=9, m=6)
    b((-3.9, 3.1, -3.3), (2.2, .08, .5), C("#b8743f", PLANK))
    for i, (x, c) in enumerate(((-4.7, "#d8463f"), (-4.3, "#f2c84b"), (-3.9, "#53b27a"), (-3.5, "#ffffff"), (-3.15, "#3f9fcf"))):
        m.shape(K + V(x, 3.14, -3.3), [.01, .13, .14, .12, .13], [0, 0, .22, .30, .34], C(c, METAL), 0, I3, 17)
    frame(m, K + V(-2.35, 2.55, -3.5), I3, .85, .85, "us"); frame(m, K + V(2.45, 2.75, -3.5), I3, .8, .7, "sea")
    # party bunting
    for j in range(17):
        u = j / 16
        x, y = -4.6 + 9.2 * u, 4.25 - .55 * sin(pi * u) - .16 * abs(sin(3 * pi * u))
        q = K + V(x, y, -3.25)
        tri = np.array([[q + V(-.2, 0, 0), q + V(.2, 0, 0)], [q + V(0, -.42, 0), q + V(.001, -.42, 0)]])
        m.add(tri[::-1], C(("#e0506a", "#f2c84b", "#3f9fcf", "#53b27a")[j % 4], CLOTH), n=np.broadcast_to(V(0, .2, .98), (2, 2, 3)), closed=False)
    m.shape(K, [.01, 2.3, 2.3], [.012, .012, 0], C("#c9574e", KNIT), 0, I3, 49); m.shape(K, [.01, 2.0, 2.0], [.02, .02, 0], C("#f3e6cf", KNIT), 0, I3, 49)
    # table
    m.shape(K, [.01, .5, .46, .12, .10, .12, .34], [0, 0, .08, .14, .6, .98, 1.02], C("#8a5a3c", PLANK), 0, I3, 27)
    m.shape(K, [.01, .84, .87, .84, .01], [1.02, 1.02, 1.06, 1.10, 1.10], C("#b8743f", PLANK), 0, I3, 49); m.shape(K, [.01, .56, .56], [1.112, 1.112, 1.10], C("#fdf3e0", CLOTH), 0, I3, 49)
    chair(m, K + V(-1.22, 0, .02), pi / 2); chair(m, K + V(1.22, 0, .02), -pi / 2)


def lampshade(m, t, sw=0.0):
    a = .03 * sin(t * 1.4) + sw * .5 * sin(t * 7)
    R = roll(a)
    p = K + V(0, 4.68, 0)
    q = p + R @ V(0, -1.05, 0)
    m.rod(p, q, .02, C("#2a2530"), 0, 7); m.shape(q, [.52, .40, .14, .04], [-.30, -.06, .10, .14], C("#e0605a", METAL), 0, R, 31); m.ball(q + R @ V(0, -.24, 0), .13, C("#fff0b8", GLOW), n=15, m=11)


def soup(m, p, t, level=1.0):
    m.shape(p, [.01, .14, .24, .27, .25, .24], [0, 0, .10, .19, .19, .15], C("#fdfbf5", METAL), 0, I3, 31); m.shape(p, [.225, .01], [.135 * level + .01, .14 * level + .01], C("#d8502e"), 0, I3, 27)
    for i in range(5):
        m.ball(p + V(.12 * cos(i * 2.2), .148 * level, .12 * sin(i * 2.2)), (.035, .015, .03), C(("#f2c84b", "#6db35a")[i % 2]), n=8, m=6)
    u = (np.arange(6) / 6 + t * .42) % 1
    m.air.emit(np.stack((p[0] + .06 * np.sin(u * 7 + t), p[1] + .22 + .6 * u, np.full(6, p[2])), 1), .05 + .10 * u, .20 * (1 - u), 2, u)


def spoon(m, a, b):
    """Handle from a to b, the scoop at b."""
    m.rod(a, b, .015, C("#e9e4dc", METAL), 0, 8); m.ball(b, (.045, .030, .045), C("#e9e4dc", METAL), n=13, m=9)


def debris(m, o, age, n=46, spread=9.0, seed=4):
    """Marble chunks, window panes and coins raining out of the tower."""
    if age <= 0 or age > 2.6:
        return
    r = np.random.default_rng(seed)
    for i in range(n):
        a = r.uniform(0, 2 * pi); v = r.uniform(.3, 1) * spread; y0, d0, s = r.uniform(4, 26), r.uniform(0, .7), r.uniform(.14, .42)
        w = r.uniform(-7, 7, 2)
        u = age - d0
        if u <= 0:
            continue
        p = o + V(cos(a) * v * u * .8, y0 + 3 * u - 9.8 * u * u, abs(sin(a)) * -v * u * .8)
        if p[1] < .1:
            continue
        k = i % 4
        R = tilt(w[0] * u) @ roll(w[1] * u)
        if k == 3:
            m.shape(p, [.01, .20, .20, .01], [0, 0, .05, .05], C("#ffd34f", METAL), 0, R, 13)
        else:
            m.box(p, V(s, s * (.8, .25, .6)[k], s * (1, 1.2, .5)[k]), (C("#f6efe6", MARBLE), C("#4a86c9", GLASS), C("#cfc6bd"))[k], 0, R)


def cake(m, p, t):
    for y, r, c in ((0, .34, "#fff3e6"), (.20, .24, "#ffb3c4")):
        m.shape(p + V(0, y, 0), [.01, r, r, .01], [0, 0, .20, .20], C(c), 0, I3, 31)
        for i in range(12):
            a = i * pi / 6
            m.ball(p + V(r * cos(a), y + .19, r * sin(a)), .042, C("#ff6f8f" if y == 0 else "#fff3e6"), n=9, m=7)
    for i in range(6):
        a = i * pi / 3 + .3
        q = p + V(.15 * cos(a), .40, .15 * sin(a))
        m.rod(q, q + V(0, .15, 0), .014, C(("#3f9fcf", "#f2c84b", "#53b27a")[i % 3]), 0, 7); m.ball(q + V(.004 * sin(t * 19 + i), .19, 0), (.02, .036 + .006 * sin(t * 23 + i * 2), .02), C("#ffb02e", GLOW), n=9, m=7)


def attic(m):
    b = lambda p, s, k, R=I3: box(m, AT, R, p, s, k)
    for i in range(10):
        b((0, -.06, -3.6 + i * .8), (9, .12, .78), C("#a9713f" if i % 2 else "#9c6638", PLANK))
    b((0, 2.6, -3.9), (9, 5.6, .2), C("#c79a66", PLANK))
    for s in (-1, 1):
        R = roll(s * .72)
        m.box(AT + V(s * 3.05, 2.55, 0), V(.2, 6.6, 8.4), C("#b98a56", PLANK), 0, roll(s * .62))
        for z in (-3.4, -1.2, 1.0, 3.0):
            m.box(AT + V(s * 2.92, 2.55, z), V(.26, 6.5, .22), C("#7d5230", PLANK), 0, roll(s * .62))
    m.shape(AT + V(0, 3.1, -3.86), [.01, .92, .92, .74, .74], [.05, .05, .16, .16, .05], C("#fff6e6"), 0, tilt(pi / 2), 37); m.shape(AT + V(0, 3.1, -3.80), [.74, .01], [.06, .07], C("#bfe6ff", GLOW), 0, tilt(pi / 2), 37)
    b((0, 3.1, -3.68), (1.5, .08, .06), C("#fff6e6")); b((0, 3.1, -3.68), (.08, 1.5, .06), C("#fff6e6"))
    m.shape(AT, [.01, 1.25, 1.25], [.012, .012, 0], C("#6f7fb8", KNIT), 0, I3, 41); m.shape(AT, [.01, 1.02, 1.02], [.02, .02, 0], C("#8f9fd6", KNIT), 0, I3, 41)
    # ceiling between the slopes, tie beams, a bulb on a wire
    b((0, 5.12, 0), (3.4, .16, 8.4), C("#c79a66", PLANK))
    for z in (-3.4, -1.2, 1.0, 3.0):
        b((0, 4.98, z), (3.3, .24, .22), C("#7d5230", PLANK)); b((0, 4.30, z), (4.3, .16, .16), C("#7d5230", PLANK))
    m.rod(AT + V(.9, 5, -1.2), AT + V(.9, 4.05, -1.2), .015, C("#2a2530"), 0, 6); m.ball(AT + V(.9, 3.95, -1.2), .10, C("#fff0b8", GLOW), n=13, m=9)
    b((0, .12, -3.76), (9, .24, .08), C("#7d5230", PLANK))
    # forgotten things along the walls: the middle stays empty
    def carton(x, z, yaw, w, h, d, y=0.0, open_=False):
        R = rot(yaw); o = AT + V(x, y, z)
        box(m, o, R, (0, h / 2, 0), (w, h, d), C("#c99a5f")); box(m, o, R, (0, h * .5, d / 2 + .004), (w * .16, h, .01), C("#e8cf9c")); box(m, o, R, (0, h + .003, 0), (w * .16, .01, d), C("#e8cf9c"))
        box(m, o, R, (w * .27, h * .28, d / 2 + .006), (w * .2, h * .2, .01), C("#a8743a"))
    carton(-2.55, -3.05, .15, 1.15, .82, .9); carton(-2.45, -3.1, -.2, .8, .58, .66, .82); carton(-3.2, -1.6, .5, .95, .7, .8); carton(2.75, -.4, -.35, .9, .66, .8)
    o, R = AT + V(2.35, 0, -3.0), rot(-.22)                              # travelling trunk
    box(m, o, R, (0, .36, 0), (1.5, .72, .8), C("#8a3f38", PLANK)); box(m, o, R, (0, .78, 0), (1.54, .16, .84), C("#a34c42", PLANK))
    for x in (-.55, .55):
        box(m, o, R, (x, .44, 0), (.10, .90, .87), C("#5b3322"))
    box(m, o, R, (0, .66, .43), (.18, .22, .05), C("#f0bf4a", METAL))
    o, k, k2 = AT + V(2.2, .87, -2.95), C("#b98552", KNIT), C("#ead0a4", KNIT)       # an old stuffed bear on it
    m.ball(o + V(0, .22, 0), (.20, .23, .18), k, n=19, m=13); m.ball(o + V(0, .56, .02), .18, k, n=19, m=13); m.ball(o + V(0, .52, .17), (.09, .07, .06), k2, n=13, m=9); m.ball(o + V(0, .545, .225), .024, C("#2a2030"), n=8, m=6)
    for d in (-1, 1):
        m.ball(o + V(.14 * d, .71, 0), .065, k, n=11, m=8); m.ball(o + V(.065 * d, .61, .175), .022, C("#2a2030"), n=8, m=6); m.ball(o + V(.20 * d, .27, .08), (.07, .14, .07), k, 0, roll(.6 * d), 11, 8); m.ball(o + V(.13 * d, .06, .17), (.075, .075, .14), k, n=11, m=8)
    frame(m, AT + V(-1.25, .43, -3.62), tilt(-.14), .95, .8, "sea")
    for s, z in ((-1, -3.72), (1, -3.72)):                               # cobwebs in the corners
        c = AT + V(s * 1.55, 4.86, z)
        for j in range(5):
            a = -pi / 2 + s * (-.15 - j * .30) * -1
            m.rod(c, c + V(-s * abs(cos(a)) * .75, sin(a) * .75, .01), .006, C("#ffffff"), 0, 5)
        for q in (.25, .45, .65):
            pts = [c + V(-s * abs(cos(-pi / 2 + s * (.15 + j * .30))) * q, sin(-pi / 2 + s * (.15 + j * .30)) * q, .01) for j in range(5)]
            for u, v in zip(pts, pts[1:]):
                m.rod(u, v, .005, C("#ffffff"), 0, 5)


def basket(m, o, note=True, lift=0.0):
    w, dk = C("#d9a860", KNIT), C("#a8743a", KNIT)
    m.shape(o, [.01, .46, .56, .62, .60, .52], [0, 0, .14, .40, .42, .30], w, 0, I3, 33, .72)
    for y, r in ((.05, .50), (.40, .62)):
        a = np.linspace(0, 2 * pi, 27)
        q = [o + V(r * cos(x), y, r * .72 * sin(x)) for x in a]
        for u, v in zip(q, q[1:]):
            m.rod(u, v, .035, dk, 0, 7)
    a = np.linspace(0, pi, 15)
    q = [o + V(.60 * cos(x), .40 + .52 * sin(x), 0) for x in a]
    for u, v in zip(q, q[1:]):
        m.rod(u, v, .035, dk, 0, 8)
    m.ball(o + V(0, .34, 0), (.52, .13, .36), C("#8fc4ea", CLOTH), 0, I3, 27, 13); m.ball(o + V(-.24, .42, 0), (.20, .09, .20), C("#ffffff", CLOTH), 0, I3, 19, 11)
    m.ball(o + V(.42, .36, .26), (.17, .06, .06), C("#8fc4ea", CLOTH), 0, roll(-.6), 13, 9)


def paper(m, p, R, w=.62, h=.42, pat=NOTE):
    q = np.array([[[-.5, -.5, 0], [.5, -.5, 0]], [[-.5, .5, 0], [.5, .5, 0]]], float)
    m.add((q * V(w, h, 1)) @ R.T + p, C("#ffffff", pat), n=np.broadcast_to(R[:, 2], (2, 2, 3)), uv=q, closed=False)
    m.box(p - R[:, 2] * .012, V(w, h, .012), C("#efe2c4"), 0, R)


def seal(m, p, R, s=1.0):
    m.shape(p, [.005, .075 * s, .085 * s, .07 * s, .005], [0, 0, .012, .026, .026], C("#c22233", METAL), 0, R @ tilt(pi / 2), 23)
    a = np.linspace(pi / 2, pi / 2 + 2 * pi, 11)
    r = np.where(np.arange(11) % 2, .026, .060) * s
    ring = np.stack((r * np.cos(a), r * np.sin(a), 0 * a + .028 * s + .004), 1)
    q = np.stack((ring, np.repeat([[0, 0, .040 * s + .004]], 11, 0)))
    m.add(q @ R.T + p, C("#f6cf5e", METAL), n=np.broadcast_to(R[:, 2], (2, 11, 3)), closed=False)


STEP, RISE = .52, .30
stair_y = lambda x, z: RISE * np.clip(np.floor((x - ST[0]) / STEP + 1e-6) + 1, -20, 60)


def stairs(m):
    for i in range(-14, 44):
        x = ST[0] + (i + .5) * STEP
        y = RISE * (i + 1)
        m.box(V(x, y - .10, 0), V(STEP + .06, .10, 2.2), C("#b8743f", PLANK)); m.box(V(x + STEP / 2 - .03, y - .0, 0), V(.05, .22, 2.1), C("#fff6e6"))
        m.box(V(x, y - .06, 0), V(STEP + .07, .04, 1.1), C("#c9574e", KNIT))
        m.box(V(x, y - 2.7, -1.12), V(STEP + .02, 5.3, .08), C("#fff6e6", PLANK))
        m.box(V(x, y + 2.4, -1.35), V(STEP + .02, 9.4, .14), C(("#7fb0a8", "#f4c95d", "#d98fb0", "#6fb7c9")[(i // 8) % 4], PLAIN))
        if i % 8 == 4:
            window(m, V(x, y, -1.25), I3, 0, 2.2, 0, 1.0, 1.3, "#fff6e6", False)
        if i % 8 == 0:
            frame(m, V(x, y + 2.1, -1.25), I3, .7, .7, "us" if i % 16 else "sea")


# ---------------- broadcast gear ----------------
def lectern(m, o, yaw):
    R = rot(yaw)
    b = lambda p, s, k, r=R: box(m, o, r, p, s, k)
    b((0, .06, 0), (1.15, .12, .75), C("#5b3322", PLANK)); b((0, .55, 0), (.86, .95, .5), C("#7a4527", PLANK)); m.box(o + R @ V(0, 1.10, .03), V(1.1, .10, .72), C("#5b3322", PLANK), 0, R @ tilt(.25))
    m.shape(o + R @ V(0, .62, .26), [.005, .22, .22, .005], [0, 0, .04, .04], C("#f0bf4a", METAL), 0, R @ tilt(pi / 2), 27)
    for x in (-.22, 0, .22):
        q = o + R @ V(x * 1.2, 1.12, .20)
        m.rod(q, q + R @ V(-x * .3, .34, -.06), .016, C("#2a2530", METAL), 0, 7); m.ball(q + R @ V(-x * .3, .40, -.07), (.055, .075, .055), C(("#d8463f", "#2a2530", "#3f9fcf")[int(x * 5 + 1.2)], KNIT), 0, R, 13, 9)


def tvcam(m, o, yaw, t):
    R = rot(yaw)
    k = C("#2f3340", METAL)
    for a in (0, 2.1, 4.2):
        m.rod(o + V(.45 * cos(a), 0, .45 * sin(a)), o + V(0, 1.30, 0), .03, k, 0, 7)
    b = lambda p, s, c: box(m, o + V(0, 1.55, 0), R, p, s, c)
    b((0, 0, 0), (.42, .46, .95), k); b((0, .32, -.1), (.12, .18, .5), k); m.shape(o + V(0, 1.55, 0) + R @ V(0, 0, .47), [.17, .17, .21, .21, .17], [0, .2, .22, .4, .4], C("#1d1f28", METAL), 0, R @ tilt(pi / 2), 23)
    m.shape(o + V(0, 1.55, 0) + R @ V(0, 0, .80), [.165, .12, .001], [0, .025, .035], C("#6fb4d8", METAL), 0, R @ tilt(pi / 2), 23); b((-.27, .15, -.2), (.12, .12, .12), C("#ff3030", GLOW) if sin(t * 6) > -.3 else C("#5b1010"))


def world(m):
    city.town(m, home=False, hall=0, skip=((-1, 0),))
    kitchen(m); attic(m); stairs(m)
