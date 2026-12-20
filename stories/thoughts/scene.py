"""What if your crush could hear your thoughts?
Ryu asked Lily (his crush) on a date. Locations: cafe (day) -> inside his head (white void) -> street outside the cafe (dusk)."""

from math import sin, cos, pi
import numpy as np
from engine.scene import Scene
from engine.camera import Shot
from engine.characters import pose
from engine.characters.presets import CharacterSpec
from engine.animation import walk
from engine.core import V, rot, unit
from engine.environments import terrain, pine, bank, house, lantern

ryu = CharacterSpec("Ryu", "idol", "#f6cfae", "#141418", "#ffffff", hair="#f2f2f6", ratio=1.0, band=(0.96, 1.04))
lily = CharacterSpec("Lily", "idolf", "#ffd9c4", "#e9dcc4", "#2b2b30", hair="#f5cd5a", hat="#ff9fc0",
                     mouth="#e0507a", ratio=1.05, band=(1.01, 1.09))

HEAD = 2.85            # head height above the feet
SX, VX = 60.0, -80.0   # street and void are built far from the cafe
# cafe: standing at a tall round table by the window
RYU_C, LILY_C, TABLE = V(-0.8, 0, 0.25), V(0.9, 0, 0.3), V(0.05, 0, 0.35)
# void
RYU_V, LILY_V = V(VX, 0, 0), V(VX + 1.6, 0, -0.8)
# street
RYU_S = V(SX - 1.0, 0, 0.6)
LILY_S0, LILY_YAW_S = V(SX + 2.0, 0, 0.0), -1.2
WALK0, WALK_T, CAD, STRIDE = 50.55, 1.6, 2.0, 0.5
LILY_S1 = LILY_S0 + rot(LILY_YAW_S) @ V(0, 0, WALK_T * CAD * STRIDE)

# segment boundaries (scene time = voice time)
CAFE1, VOID1, CAFE2, VOID2, STREET = 0.0, 5.8, 16.4, 41.7, 49.4


def where(t):
    if t < VOID1:
        return "cafe"
    if t < CAFE2:
        return "flash"
    if t < VOID2:
        return "cafe"
    if t < STREET:
        return "void"
    return "street"


# ---------------- world ----------------
def cafe(m):
    o = V(0, 0, 0)
    m.box(o + V(0, -0.06, 0), V(14, 0.12, 12), 10)                     # wooden floor
    wall = lambda x, y, w, h: m.box(V(x, y, -2.4), V(w, h, 0.3), 47, 0.75)
    wall(-4.6, 3.5, 5.4, 7.0); wall(5.0, 3.5, 6.2, 7.0)                 # wall left / right of the window
    wall(0.3, 0.55, 4.0, 1.1); wall(0.3, 5.75, 4.0, 2.5)                # under / above the window
    for x in (-1.7, 0.3, 2.3):
        m.box(V(x, 2.8, -2.38), V(0.12, 3.6, 0.2), 10)                  # window frames
    m.box(V(0.3, 1.15, -2.2), V(4.2, 0.14, 0.5), 10)                    # window sill
    m.box(V(0.3, 4.55, -2.38), V(4.0, 0.12, 0.2), 10)
    m.box(V(-4.3, 2.6, -2.22), V(2.6, 0.1, 0.4), 10)                    # shelf
    for i, k in enumerate((30, 31, 32, 31)):
        m.shape(V(-5.2 + i * 0.6, 2.65, -2.2), [0.13, 0.15, 0.12, 0.07, 0.01], [0, 0.12, 0.3, 0.38, 0.4], k, n=12)
    m.box(V(4.2, 3.4, -2.22), V(1.6, 1.1, 0.06), 31); m.box(V(4.2, 3.4, -2.2), V(1.35, 0.85, 0.06), 30)   # picture
    # tall round table + cups + flower
    m.rod(TABLE, TABLE + V(0, 1.85, 0), 0.06, 35)
    m.shape(TABLE + V(0, 1.85, 0), [0.62, 0.62, 0.01], [0, 0.07, 0.07], 10, n=33)
    m.shape(TABLE, [0.35, 0.3, 0.01], [0, 0.05, 0.06], 35, n=21)
    for d in (-1, 1):
        cup = TABLE + V(d * 0.32, 1.92, 0.05)
        m.shape(cup, [0.09, 0.1, 0.11, 0.115, 0.01], [0, 0.06, 0.16, 0.22, 0.22], 13, n=14)
        m.shape(cup + V(0, 0.2, 0), [0.1, 0.01], [0, 0.005], 14, n=14)
    m.shape(TABLE + V(0, 1.92, -0.15), [0.07, 0.08, 0.05, 0.03], [0, 0.1, 0.22, 0.26], 13, n=10)
    m.rod(TABLE + V(0, 2.1, -0.15), TABLE + V(0.02, 2.45, -0.15), 0.012, 23)
    m.ball(TABLE + V(0.02, 2.48, -0.15), 0.07, 30, n=10, m=7)
    # pendant lamp
    m.rod(TABLE + V(0, 4.4, 0), TABLE + V(0, 7, 0), 0.02, 35)
    m.shape(TABLE + V(0, 4.1, 0), [0.01, 0.42, 0.36, 0.1, 0.01], [0, 0.0, 0.18, 0.32, 0.33], 35, n=21)
    m.ball(TABLE + V(0, 4.08, 0), 0.13, 46, n=10, m=7)
    # the street outside the window
    for k, x in enumerate(range(-12, 14, 8)):
        house(m, V(x, 0, -11 - (k % 2)), w=7, h=6 + (k % 3), c=0.2 + 0.2 * (k % 3), shop=k % 2 == 0)


def street(m):
    for k, x in enumerate(range(-24, 26, 9)):
        house(m, V(SX + x, 0, -9.5 - (k % 2) * 1.2), w=7.5, h=6 + (k % 3), c=0.15 + 0.2 * (k % 4), shop=k % 2 == 0)
    for k, x in enumerate(range(-20, 22, 10)):
        house(m, V(SX + x + 4, 0, 17), w=7, h=6, c=0.3 + 0.15 * (k % 3), shop=k % 2 == 1)
    for x in (-6.5, -1.5, 3.5, 8.5):
        m.rod(V(SX + x, 0, -3.2), V(SX + x, 3.2, -3.2), 0.05, 35)
        lantern(m, V(SX + x, 3.55, -3.2))
    rng = np.random.default_rng(3)
    for i in range(6):
        x = rng.uniform(-18, 18)
        pine(m, V(SX + x, 0, -6.5), rng.uniform(3, 4.5), i)
        bank(m, V(SX + x, 0.05, -6.5), (1.2, 0.5, 1.0))


def void(m):
    m.box(V(VX, 6, 0), V(40, 14, 40), 42)          # a white room with no edges
    m.box(V(VX, -0.05, 0), V(40, 0.1, 40), 42)


def world(m):
    terrain(m, np.linspace(-120, 120, 120), np.linspace(-65, 45, 80), lambda x, z: 0 * x)
    cafe(m); street(m); void(m)


# ---------------- acting ----------------
def ryu_face(t):
    for a, b, e in [(2.45, 5.8, "surprised"), (16.4, 19.9, "smile"), (21.2, 26.1, "sad"), (27.7, 31.3, "determined"),
                    (31.3, 35.55, "determined"), (35.55, 36.5, "smile"), (36.5, 37.4, "determined"), (37.4, 38.6, "smile"),
                    (38.6, 39.25, "determined"), (39.25, 41.7, "blush"), (41.7, 47.6, "determined"), (47.6, 49.4, "surprised"),
                    (49.4, 52.2, "surprised"), (52.2, 56.9, "blush"), (56.9, 61.0, "neutral"), (61.0, 72.0, "blush")]:
        if a <= t < b:
            return e
    return "smile"


def lily_face(t):
    laugh = 39.3 < t < 41.2 or 35.7 < t < 36.4 or 37.55 < t < 38.3
    if laugh:
        return "squint"
    for a, b, e in [(0, 2.45, "blush"), (5.8, 16.4, "smile"), (19.9, 21.2, "blush"), (26.1, 27.7, "blush"),
                    (41.2, 41.7, "blush"), (47.6, 49.4, "smile"), (61.0, 72.0, "blush")]:
        if a <= t < b:
            return e
    return "smile"


def head_pos(name, t):
    loc = where(t)
    if name == "ryu":
        base = {"cafe": RYU_C, "void": RYU_V, "street": RYU_S, "flash": RYU_V + V(0, -20, 0)}[loc]
    else:
        if loc == "street":
            u = min(max(t - WALK0, 0), WALK_T)
            base = LILY_S0 + rot(LILY_YAW_S) @ V(0, 0, u * CAD * STRIDE)
        else:
            base = {"cafe": LILY_C, "void": LILY_V, "flash": V(VX, 0, 0)}[loc]
    return np.array(base) + np.array([0, HEAD, 0.08])


def animate(m, t):
    loc = where(t)
    breathe = 0.04 * sin(t * 2.1)
    if loc == "cafe":
        jump = 0.08 * max(0.0, 1 - abs(t - 2.7) / 0.25)                 # Ryu jumps when she says "cute"
        pose(m, t, ryu, RYU_C, yaw=0.75, turn=-0.1 + (0.35 if 39.25 < t < 41.7 else 0), nod=-0.04 + breathe * 0.3,
             bob=jump, expression=ryu_face(t), id="ryu")
        laugh = 1.0 if 39.3 < t < 41.2 else 0.0
        giggle = 1.0 if (35.7 < t < 36.4 or 37.55 < t < 38.3) else 0.0
        hide = 1.0 if 26.1 < t < 27.7 else 0.0
        pose(m, t, lily, LILY_C, yaw=-0.75, turn=-0.1 - 0.12 * laugh + 0.5 * hide, nod=-0.18 * laugh - 0.05 * giggle + 0.15 * hide,
             bob=laugh * 0.05 * abs(sin(t * 22)) + giggle * 0.02 * abs(sin(t * 18)), expression=lily_face(t), id="lily")
    elif loc == "flash":
        pose(m, t, lily, V(VX, 0, 0), yaw=0.0, nod=-0.05, bob=0.03 * sin(t * 3), expression=lily_face(t), id="lily")
        for i in range(14):                                               # sparkles of the new power
            a = t * 1.4 + i * 2 * pi / 14
            m.ball(V(VX + 1.3 * cos(a), 1.2 + 0.12 * i + 0.25 * sin(t * 3 + i), 1.3 * sin(a)), 0.06, 46, n=8, m=6)
    elif loc == "void":
        pose(m, t, ryu, RYU_V, yaw=0.25, turn=-0.1 if t < 47.6 else 0.5, nod=breathe * 0.4, expression=ryu_face(t), id="ryu")
        if t > 47.6:
            pose(m, t, lily, LILY_V, yaw=-0.5, expression=lily_face(t), id="lily")
    else:
        pose(m, t, ryu, RYU_S, yaw=0.6, turn=0.25, nod=-0.03 + breathe * 0.3, expression=ryu_face(t), id="ryu")
        if WALK0 <= t < WALK0 + WALK_T:
            walk(m, t - WALK0, lily, LILY_S0, yaw=LILY_YAW_S, stride=STRIDE, cadence=CAD, expression=lily_face(t), id="lily")
        else:
            o = LILY_S0 if t < WALK0 else LILY_S1
            lean = 0.12 if 61.0 < t < 66.3 else 0.0                       # leans in to whisper
            pose(m, t, lily, o, yaw=LILY_YAW_S + (0.25 if t >= WALK0 else 0), lean=lean, nod=-0.05,
                 expression=lily_face(t), id="lily")
    if loc in ("street", "void") or (loc == "cafe" and False):
        m.air.snow(m.eye, t)


# ---------------- camera ----------------
def face(name, t):
    return head_pos(name, t) + np.array([0, -0.05, 0])


def look(name, t, yaw, dist, side=0.0, dy=-0.1, fov=38, at=None, ft=None):
    f = rot(yaw) @ V(0, 0, 1)
    s = rot(yaw) @ V(1, 0, 0)
    p = face(name, ft if ft is not None else t)
    return (at if at is not None else t, tuple(p + f * dist + s * side + V(0, dy, 0)), tuple(p), fov)


def two(t, a, b, dist=5.2, fov=42, dy=-0.2):
    pa, pb = face(a, t), face(b, t)
    mid = (pa + pb) / 2
    return (t, tuple(mid + V(0, dy, dist)), tuple(mid + V(0, -0.15, 0)), fov)


def shot(name, start, end, keys, light):
    return Shot(name, start, keys, light=light, shadow=(tuple(keys[0][2][:1]) + (0, 0), 14), sd=0.25)


def S(name, a, keys, light="noon", **kw):
    return Shot(name, a, keys, light=light, shadow=((keys[0][2][0], 0, keys[0][2][2]), 14), sd=kw.get("sd", 0.25),
                fast=kw.get("fast", ()))


shots = [
    S("hook", 0.0, [look("lily", 0.0, -0.75, 3.6, -0.2, fov=36), look("lily", 2.45, -0.75, 3.2, -0.2, fov=34)]),
    S("busted", 2.45, [look("ryu", 2.45, 0.75, 3.4, 0.15, fov=36), look("ryu", 5.8, 0.75, 3.1, 0.15, fov=36, ft=5.7)]),
    S("power", 5.8, [(5.8, (VX + 0.2, 2.6, 5.0), (VX, 2.3, 0), 44), (16.4, (VX + 0.1, 2.8, 3.0), (VX, 2.7, 0), 38)], light="alpine"),
    S("nice", 16.4, [look("ryu", 16.4, 0.75, 3.8, 0.3, fov=38), look("ryu", 19.9, 0.75, 3.5, 0.3, fov=36)]),
    S("red", 19.9, [look("lily", 19.9, -0.75, 3.4, -0.2, fov=36), look("lily", 21.2, -0.75, 3.2, -0.2, fov=35)]),
    S("jacket", 21.2, [look("ryu", 21.2, 0.75, 3.6, 0.25, fov=37), look("ryu", 26.1, 0.75, 3.3, 0.25, fov=36)]),
    S("hide", 26.1, [look("lily", 26.1, -0.75, 3.4, -0.2, fov=36), look("lily", 27.7, -0.75, 3.3, -0.2, fov=36)]),
    S("rule", 27.7, [two(27.7, "ryu", "lily", dist=6.0), two(31.3, "ryu", "lily", dist=5.4, ft=31.2) if False else two(31.3, "ryu", "lily", dist=5.4)]),
    S("pizza", 31.3, [look("ryu", 31.3, 0.75, 3.4, 0.2, fov=40), look("ryu", 38.9, 0.75, 3.6, 0.2, fov=43),
                      look("lily", 39.6, -0.75, 3.4, -0.2, fov=40), look("lily", 41.7, -0.75, 3.1, -0.2, fov=37, ft=41.6)],
      fast=((38.9, 39.7),)),
    S("nothing", 41.7, [(41.7, (VX + 0.6, 2.4, 4.4), (VX, 2.6, 0), 40), (47.5, (VX + 0.4, 2.5, 3.6), (VX, 2.65, 0), 38),
                        (49.4, (VX + 1.6, 2.7, 4.2), (VX + 0.8, 2.6, -0.4), 42)], light="alpine"),
    S("toolate", 49.4, [two(49.4, "ryu", "lily", dist=8.0, fov=46), two(52.2, "ryu", "lily", dist=6.0, fov=44)], light="dusk"),
    S("hear", 52.2, [look("lily", 52.2, -0.45, 3.4, 0.0, fov=36), look("lily", 56.9, -0.45, 3.0, 0.0, fov=33)], light="dusk"),
    S("blank", 56.9, [look("ryu", 56.9, 0.2, 3.2, 0.0, fov=34), look("ryu", 61.0, 0.2, 2.9, 0.0, fov=32)], light="dusk"),
    S("whisper", 61.0, [two(61.0, "ryu", "lily", dist=4.6, fov=40), two(66.3, "ryu", "lily", dist=4.2, fov=38)], light="dusk"),
    S("end", 66.3, [look("lily", 66.3, -0.45, 3.3, 0.0, fov=35), look("lily", 69.0, -0.45, 3.6, 0.0, fov=38),
                    two(72.0, "ryu", "lily", dist=9.0, fov=48, dy=0.6)], light="dusk"),
]

scene = Scene(length=72.0, fps=30, shots=shots, world=world, animate=animate, cast=(ryu, lily),
              cues=[(2.6, "thump"), (32.15, "click"), (33.03, "click"), (33.69, "click"), (34.34, "click"),
                    (35.68, "chime"), (37.52, "chime"), (39.4, "chime"), (44.2, "wind"), (51.0, "step"), (51.5, "step"),
                    (57.0, "click"), (62.7, "chime")])

# thought bubbles / labels drawn in post (overlay.py)
BUBBLES = [
    {"span": (13.0, 16.2), "screen": 0.22, "text": "ONLY YOURS"},
    {"who": "ryu", "span": (17.4, 19.9), "dx": 0.6, "items": [("heart", 17.9, (-0.3, 0.0)), ("txt:nice!", 18.4, (0.25, 0.05))]},
    {"who": "ryu", "span": (21.4, 26.1), "dx": 0.6, "items": [("txt:?", 22.0, (-0.4, 0.0)), ("txt:sick?", 23.4, (0.2, -0.2)), ("txt:jacket?", 24.8, (0.1, 0.3))]},
    {"span": (28.3, 31.2), "screen": 0.2, "text": "RULE #1: NEVER THINK ABOUT HER"},
    {"who": "ryu", "span": (31.9, 38.7), "dx": 0.6, "items": [
        ("pizza", 32.15, (-0.45, 0.05)), ("pizza", 33.03, (0.0, -0.3)), ("pizza", 33.69, (0.45, 0.05)),
        ("pizza", 34.34, (-0.05, 0.3)), ("heart", 35.68, (0.35, 0.32)), ("pizza", 36.64, (-0.5, -0.3)),
        ("heart", 37.52, (0.52, -0.28))]},
    {"who": "ryu", "span": (57.2, 61.0), "dx": 0.6, "items": [("txt:loading...", 57.5, (0, 0))]},
    {"who": "lily", "span": (67.9, 72.0), "dx": -0.6, "items": [("txt:???", 68.2, (0, 0))]},
]
