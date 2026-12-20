"""The day your crush could hear your thoughts (full ~4:16 story).
8 scenes. Locations reused: cafe -> void (his head) -> street (dusk) -> cafe.
Scene start times come from layout.json (voice timing)."""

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

HEAD = 2.85
SX, VX = 60.0, -80.0
RYU_C, LILY_C, TABLE = V(-0.8, 0, 0.25), V(0.9, 0, 0.3), V(0.05, 0, 0.35)
RYU_V, LILY_V = V(VX, 0, 0), V(VX + 1.6, 0, -0.8)
# street: the two of them side by side
RYU_ST, LILY_ST = V(SX - 0.7, 0, 0.5), V(SX + 0.85, 0, 0.55)

# scene start times (from layout.json)
S1, S2, S3, S4, S5, S6, S7, S8 = 0.0, 39.91, 70.77, 98.46, 133.27, 174.07, 200.78, 228.11
END = 256.7


def where(t):
    if t < S2:
        return "cafe"
    if t < S3:
        return "void"
    if t < S5:
        return "cafe"
    if t < S8:
        return "street"
    return "cafe"


# ---------------- world (reused from the thoughts short) ----------------
INC = open(__file__.replace("scene.py", "_world.py")).read() if False else None


def cafe(m):
    o = V(0, 0, 0)
    m.box(o + V(0, -0.06, 0), V(14, 0.12, 12), 10)
    wall = lambda x, y, w, h: m.box(V(x, y, -2.4), V(w, h, 0.3), 47, 0.75)
    wall(-4.6, 3.5, 5.4, 7.0); wall(5.0, 3.5, 6.2, 7.0)
    wall(0.3, 0.55, 4.0, 1.1); wall(0.3, 5.75, 4.0, 2.5)
    for x in (-1.7, 0.3, 2.3):
        m.box(V(x, 2.8, -2.38), V(0.12, 3.6, 0.2), 10)
    m.box(V(0.3, 1.15, -2.2), V(4.2, 0.14, 0.5), 10)
    m.box(V(0.3, 4.55, -2.38), V(4.0, 0.12, 0.2), 10)
    m.box(V(-4.3, 2.6, -2.22), V(2.6, 0.1, 0.4), 10)
    for i, k in enumerate((30, 31, 32, 31)):
        m.shape(V(-5.2 + i * 0.6, 2.65, -2.2), [0.13, 0.15, 0.12, 0.07, 0.01], [0, 0.12, 0.3, 0.38, 0.4], k, n=12)
    m.box(V(4.2, 3.4, -2.22), V(1.6, 1.1, 0.06), 31); m.box(V(4.2, 3.4, -2.2), V(1.35, 0.85, 0.06), 30)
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
    m.rod(TABLE + V(0, 4.4, 0), TABLE + V(0, 7, 0), 0.02, 35)
    m.shape(TABLE + V(0, 4.1, 0), [0.01, 0.42, 0.36, 0.1, 0.01], [0, 0.0, 0.18, 0.32, 0.33], 35, n=21)
    m.ball(TABLE + V(0, 4.08, 0), 0.13, 46, n=10, m=7)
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
    m.box(V(VX, 6, 0), V(40, 14, 40), 42)
    m.box(V(VX, -0.05, 0), V(40, 0.1, 40), 42)


def world(m):
    terrain(m, np.linspace(-120, 120, 120), np.linspace(-65, 45, 80), lambda x, z: 0 * x)
    cafe(m); street(m); void(m)


# ---------------- acting ----------------
def ryu_face(t):
    # S1: calm -> busted when she answers his thought (~29s)
    if t < S2:
        return "surprised" if t >= 29.0 else "smile"
    # S2 void: panic/realization
    if t < S3:
        return "surprised"
    # S3 cafe: comedy panic
    if t < S4:
        return "determined"
    # S4 cafe: the confession thought
    if t < S5:
        return "sad" if t < S4 + 18 else "blush"
    # S5 street: warm
    if t < S6:
        return "blush"
    # S6 street: fear
    if t < S7:
        return "sad"
    # S7 street: blank/blush
    if t < S8:
        return "blush"
    return "smile"


def lily_face(t):
    if t < S2:
        return "smile"
    if t < S3:
        return "squint"          # grinning in his head
    if t < S4:
        return "smile"
    if t < S5:
        return "blush"           # moved by what she heard
    if t < S6:
        return "blush"
    if t < S7:
        return "neutral"         # unreadable during the crisis
    if t < S8:
        return "blush"
    return "smile"


def head_pos(name, t):
    loc = where(t)
    if name == "ryu":
        base = {"cafe": RYU_C, "void": RYU_V, "street": RYU_ST}[loc]
    else:
        base = {"cafe": LILY_C, "void": LILY_V, "street": LILY_ST}[loc]
    return np.array(base) + np.array([0, HEAD, 0.08])


def animate(m, t):
    loc = where(t)
    br = 0.04 * sin(t * 2.1)
    if loc == "cafe":
        jump = 0.08 * max(0.0, 1 - abs(t - 29.3) / 0.3) if t < S2 else 0.0   # flinch when busted
        lean_w = 0.12 if (S8 + 20) < t < END else 0.0                         # leans in to whisper at the very end
        pose(m, t, ryu, RYU_C, yaw=0.75, turn=-0.1, nod=-0.04 + br * 0.3, bob=jump,
             expression=ryu_face(t), id="ryu")
        laugh = 1.0 if (S3 + 6 < t < S3 + 9) else 0.0
        pose(m, t, lily, LILY_C, yaw=-0.75, turn=-0.1 - 0.12 * laugh, nod=-0.05 - 0.15 * laugh,
             bob=laugh * 0.05 * abs(sin(t * 20)), lean=lean_w, expression=lily_face(t), id="lily")
    elif loc == "void":
        pose(m, t, ryu, RYU_V, yaw=0.25, turn=-0.1, nod=br * 0.4, expression=ryu_face(t), id="ryu")
        pose(m, t, lily, LILY_V, yaw=-0.5, nod=-0.05, bob=0.03 * sin(t * 3), expression=lily_face(t), id="lily")
        for i in range(14):
            a = t * 1.4 + i * 2 * pi / 14
            m.ball(V(VX + 1.3 * cos(a), 1.2 + 0.1 * i + 0.25 * sin(t * 3 + i), 1.3 * sin(a) - 0.8), 0.05, 46, n=8, m=6)
    else:  # street
        turn_r = -0.15 if t >= S7 else 0.1                                    # Ryu turns to her at the confession
        pose(m, t, ryu, RYU_ST, yaw=0.1, turn=turn_r, nod=-0.03 + br * 0.3, expression=ryu_face(t), id="ryu")
        # Lily faces him most of the time; during the crisis (S6) she turns away, then turns back at S7
        if S6 <= t < S7:
            lyaw = 0.1 + min(1.0, (t - S6) / 1.2) * 1.4                       # turns away
        elif t >= S7:
            lyaw = -0.3 - min(1.0, (t - S7) / 1.0) * 0.1                      # turned back toward him
        else:
            lyaw = -0.2
        lean = 0.1 if t >= S7 + 10 else 0.0
        pose(m, t, lily, LILY_ST, yaw=lyaw, nod=-0.05, lean=lean, expression=lily_face(t), id="lily")
    if loc in ("street", "void"):
        m.air.snow(m.eye, t)


# ---------------- camera ----------------
def face(name, t):
    return head_pos(name, t) + np.array([0, -0.05, 0])


def look(name, t, yaw, dist, side=0.0, dy=-0.1, fov=38, at=None, ft=None):
    f = rot(yaw) @ V(0, 0, 1)
    s = rot(yaw) @ V(1, 0, 0)
    p = face(name, ft if ft is not None else t)
    return (at if at is not None else t, tuple(p + f * dist + s * side + V(0, dy, 0)), tuple(p), fov)


def two(t, a, b, dist=5.2, fov=42, dy=-0.2, ft=None):
    tt = ft if ft is not None else t
    pa, pb = face(a, tt), face(b, tt)
    mid = (pa + pb) / 2
    return (t, tuple(mid + V(0, dy, dist)), tuple(mid + V(0, -0.15, 0)), fov)


def S(name, a, keys, light="noon", **kw):
    return Shot(name, a, keys, light=light, shadow=((keys[0][2][0], 0, keys[0][2][2]), 14),
                sd=kw.get("sd", 0.25), fast=kw.get("fast", ()))


shots = [
    # SCENE 1 - cafe: she arrives, then the thought she shouldn't have heard
    S("s1a", S1, [two(S1, "ryu", "lily", dist=6.2, fov=46), two(20.0, "ryu", "lily", dist=5.2, fov=42)]),
    S("s1b", 20.0, [look("lily", 20.0, -0.75, 3.6, -0.2, fov=36), look("lily", 29.0, -0.75, 3.2, -0.2, fov=34)]),
    S("s1c", 29.0, [look("ryu", 29.0, 0.75, 3.3, 0.15, fov=36), look("ryu", S2, 0.75, 3.1, 0.15, fov=36, ft=S2 - 0.2)]),
    # SCENE 2 - void: realization
    S("s2", S2, [(S2, (VX + 0.3, 2.6, 5.0), (VX, 2.4, 0), 44), (S3, (VX + 0.2, 2.8, 3.2), (VX, 2.6, 0), 38)], light="alpine"),
    # SCENE 3 - cafe: comedy panic, pizza, rule
    S("s3a", S3, [look("ryu", S3, 0.75, 3.6, 0.2, fov=40), look("ryu", S3 + 9, 0.75, 3.3, 0.2, fov=43)]),
    S("s3b", S3 + 9, [two(S3 + 9, "ryu", "lily", dist=5.6, fov=44), two(S4, "ryu", "lily", dist=5.2, fov=42, ft=S4 - 0.2)]),
    # SCENE 4 - cafe: the real thought slips out
    S("s4a", S4, [look("ryu", S4, 0.75, 3.8, 0.2, fov=38), look("ryu", S4 + 18, 0.75, 3.3, 0.2, fov=35)]),
    S("s4b", S4 + 18, [look("lily", S4 + 18, -0.75, 3.4, -0.2, fov=35), look("lily", S5, -0.75, 3.1, -0.2, fov=34, ft=S5 - 0.2)]),
    # SCENE 5 - street: the walk
    S("s5a", S5, [two(S5, "ryu", "lily", dist=7.0, fov=46), two(S5 + 20, "ryu", "lily", dist=5.6, fov=42)], light="dusk"),
    S("s5b", S5 + 20, [look("lily", S5 + 20, -0.3, 3.4, 0.0, fov=36), look("lily", S6, -0.3, 3.2, 0.0, fov=35, ft=S6 - 0.2)], light="dusk"),
    # SCENE 6 - street: the fear, she turns away
    S("s6", S6, [two(S6, "ryu", "lily", dist=6.0, fov=44), two(S7, "ryu", "lily", dist=6.6, fov=46, ft=S7 - 0.2)], light="dusk"),
    # SCENE 7 - street: she turns back, confession
    S("s7a", S7, [look("lily", S7, -0.35, 3.6, 0.0, fov=36), look("lily", S7 + 16, -0.35, 3.0, 0.0, fov=33)], light="dusk"),
    S("s7b", S7 + 16, [look("ryu", S7 + 16, 0.1, 3.2, 0.0, fov=34), look("ryu", S8, 0.1, 3.0, 0.0, fov=33, ft=S8 - 0.2)], light="dusk"),
    # SCENE 8 - cafe: resolution
    S("s8a", S8, [two(S8, "ryu", "lily", dist=6.0, fov=44), two(S8 + 20, "ryu", "lily", dist=4.8, fov=40)]),
    S("s8b", S8 + 20, [two(S8 + 20, "ryu", "lily", dist=4.6, fov=40), two(END, "ryu", "lily", dist=8.5, fov=48, dy=0.5)]),
]

scene = Scene(length=END, fps=30, shots=shots, world=world, animate=animate, cast=(ryu, lily),
              cues=[(29.3, "thump"), (S3 + 1, "click"), (S3 + 6, "chime"), (S5 + 1, "wind"),
                    (S6 + 2, "wind"), (S7, "chime"), (S8, "birds")])

BUBBLES = [
    {"who": "ryu", "span": (S3 + 1.5, S3 + 6.5), "dx": 0.6, "items": [
        ("pizza", S3 + 2.0, (-0.4, 0.05)), ("pizza", S3 + 2.8, (0.1, -0.25)), ("pizza", S3 + 3.6, (0.45, 0.1)),
        ("pizza", S3 + 4.4, (-0.1, 0.3))]},
    {"who": "ryu", "span": (S7 + 16.5, S8 - 0.3), "dx": 0.55, "items": [("txt:loading...", S7 + 17.0, (0, 0))]},
]
