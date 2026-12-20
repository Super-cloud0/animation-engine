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


def idle(t, sp=1.0, amp=1.0, ph=0.0):
    """Lively idle: weight shifts, head drift, breathing - keeps a standing character alive."""
    return dict(turn=0.09 * amp * sin(t * 0.9 * sp + ph),
                nod=0.045 * amp * sin(t * 1.3 * sp + ph + 1),
                lean=0.03 * amp * sin(t * 0.7 * sp + ph + 2),
                bob=0.03 * amp * sin(t * 1.15 * sp + ph))


def animate(m, t):
    loc = where(t)
    if loc == "cafe":
        ir = idle(t, 1.0, 1.0, 0.0)
        il = idle(t, 1.1, 1.0, 1.7)
        # S1: flinch back when she answers his thought
        flinch = max(0.0, 1 - abs(t - 29.3) / 0.45)
        # S3: comedic fast panic head-turns
        panic = 1.0 if (S3 < t < S4) else 0.0
        # S4: looks down on the confession thought, then up
        down = 1.0 if (S4 < t < S4 + 16) else 0.0
        # S8 ending: leans in to whisper
        whisper = max(0.0, min(1.0, (t - (S8 + 19)) / 1.2)) if t > S8 else 0.0
        pose(m, t, ryu, RYU_C, yaw=0.75,
             turn=ir["turn"] - 0.1 - 0.5 * flinch + panic * 0.33 * sin(t * 5.5),
             nod=-0.04 + ir["nod"] + 0.22 * flinch + down * (-0.18) + panic * 0.05 * sin(t * 6),
             lean=ir["lean"] + 0.22 * flinch - down * 0.1 + whisper * 0.2,
             bob=ir["bob"] - 0.06 * flinch + panic * 0.03 * abs(sin(t * 7)),
             expression=ryu_face(t), id="ryu")
        laugh = 1.0 if (S3 + 5.5 < t < S3 + 9) else 0.0
        leanin = 1.0 if (S4 + 16 < t < S5) else 0.0           # she leans in, moved
        pose(m, t, lily, LILY_C, yaw=-0.75,
             turn=il["turn"] - 0.1 - 0.12 * laugh + 0.12 * leanin,
             nod=-0.05 + il["nod"] - 0.16 * laugh - 0.08 * leanin,
             lean=il["lean"] + 0.1 * leanin,
             bob=il["bob"] + laugh * 0.06 * abs(sin(t * 19)),
             expression=lily_face(t), id="lily")
    elif loc == "void":
        # Ryu spinning in panic in his own head
        sway = 0.4 * sin((t - S2) * 1.6)
        pose(m, t, ryu, RYU_V, yaw=0.25 + sway,
             turn=-0.1 + 0.25 * sin((t - S2) * 2.3), nod=0.08 * sin((t - S2) * 3),
             lean=0.08 * sin((t - S2) * 1.1), bob=0.04 * sin((t - S2) * 2),
             expression=ryu_face(t), id="ryu")
        il = idle(t, 1.3, 1.4, 0.5)
        pose(m, t, lily, LILY_V, yaw=-0.5, turn=il["turn"], nod=-0.03 + il["nod"],
             lean=il["lean"], bob=0.05 * sin(t * 3), expression=lily_face(t), id="lily")
        for i in range(14):
            a = t * 1.6 + i * 2 * pi / 14
            m.ball(V(VX + 1.3 * cos(a), 1.2 + 0.1 * i + 0.3 * sin(t * 3 + i), 1.3 * sin(a) - 0.8), 0.05, 46, n=8, m=6)
    else:  # street
        ir = idle(t, 0.9, 0.8, 0.0)
        # S5 opening: they walk a few steps together, then settle
        walking = S5 + 1.0 <= t < S5 + 1.0 + 3.2
        if walking:
            tw = t - (S5 + 1.0)
            walk(m, tw, ryu, RYU_ST + V(0, 0, -1.6), yaw=0.0, stride=0.5, cadence=2.0,
                 expression=ryu_face(t), id="ryu")
            walk(m, tw, lily, LILY_ST + V(0, 0, -1.6), yaw=0.0, stride=0.5, cadence=2.0,
                 expression=lily_face(t), id="lily")
        else:
            # after the walk they stand where it ended
            rp = RYU_ST if t >= S5 + 4.2 or t < S5 + 1.0 else RYU_ST + V(0, 0, -1.6)
            lp = LILY_ST if t >= S5 + 4.2 or t < S5 + 1.0 else LILY_ST + V(0, 0, -1.6)
            slump = 1.0 if (S6 < t < S7) else 0.0                 # the fear: he slumps
            turn_r = -0.15 if t >= S7 else 0.1
            pose(m, t, ryu, rp, yaw=0.1,
                 turn=ir["turn"] + turn_r, nod=-0.03 + ir["nod"] - 0.14 * slump,
                 lean=ir["lean"] - 0.1 * slump, bob=ir["bob"],
                 expression=ryu_face(t), id="ryu")
            il = idle(t, 1.0, 0.8, 1.2)
            if S6 <= t < S7:
                lyaw = 0.1 + min(1.0, (t - S6) / 1.2) * 1.4       # turns away
            elif t >= S7:
                lyaw = -0.3 - min(1.0, (t - S7) / 1.0) * 0.1      # turned back
            else:
                lyaw = -0.2
            lean_c = 0.12 if t >= S7 + 10 else 0.0
            pose(m, t, lily, lp, yaw=lyaw, turn=il["turn"], nod=-0.05 + il["nod"],
                 lean=il["lean"] + lean_c, bob=il["bob"], expression=lily_face(t), id="lily")
    if loc in ("street", "void"):
        m.air.snow(m.eye, t)


# ---------------- camera ----------------
def face(name, t):
    return head_pos(name, t) + np.array([0, -0.05, 0])


def look(name, t, yaw, dist, side=0.0, dy=-0.1, fov=38, at=None, ft=None):
    f = rot(yaw) @ V(0, 0, 1)
    sv = rot(yaw) @ V(1, 0, 0)
    p = face(name, ft if ft is not None else t)
    return (at if at is not None else t, tuple(p + f * dist + sv * side + V(0, dy, 0)), tuple(p), fov)


def two(t, a, b, dist=5.2, fov=42, dy=-0.2, side=0.0, ft=None):
    tt = ft if ft is not None else t
    pa, pb = face(a, tt), face(b, tt)
    mid = (pa + pb) / 2
    return (t, tuple(mid + V(side, dy, dist)), tuple(mid + V(0, -0.15, 0)), fov)


def S(name, a, keys, light="noon", **kw):
    return Shot(name, a, keys, light=light, shadow=((keys[0][2][0], 0, keys[0][2][2]), 14),
                sd=kw.get("sd", 0.25), fast=kw.get("fast", ()))


# cameras MOVE within each shot (push-in / drift / slow orbit) so nothing sits still
shots = [
    # SCENE 1 - cafe: wide push-in, then singles with lateral drift
    S("s1a", S1, [two(S1, "ryu", "lily", dist=7.0, fov=48, side=-1.2), two(20.0, "ryu", "lily", dist=5.2, fov=42, side=0.8)]),
    S("s1b", 20.0, [look("lily", 20.0, -0.75, 4.0, -0.9, fov=37), look("lily", 29.0, -0.75, 3.1, 0.3, fov=34)]),
    S("s1c", 29.0, [look("ryu", 29.0, 0.75, 3.6, 0.6, fov=37), look("ryu", S2, 0.75, 2.9, -0.2, fov=36, ft=S2 - 0.2)]),
    # SCENE 2 - void: orbit around him
    S("s2", S2, [(S2, (VX - 2.2, 2.6, 4.8), (VX, 2.4, 0), 44), (S3, (VX + 2.4, 2.9, 3.2), (VX, 2.6, 0), 38)], light="alpine"),
    # SCENE 3 - cafe: push-in on panic, then drift two-shot
    S("s3a", S3, [look("ryu", S3, 0.75, 4.2, 0.8, fov=42), look("ryu", S3 + 9, 0.75, 3.0, -0.3, fov=43)]),
    S("s3b", S3 + 9, [two(S3 + 9, "ryu", "lily", dist=6.2, fov=44, side=1.0), two(S4, "ryu", "lily", dist=5.0, fov=42, side=-0.6, ft=S4 - 0.2)]),
    # SCENE 4 - cafe: slow push-in on the confession
    S("s4a", S4, [look("ryu", S4, 0.75, 4.4, 0.3, fov=38), look("ryu", S4 + 16, 0.75, 3.0, -0.2, fov=35)]),
    S("s4b", S4 + 16, [look("lily", S4 + 16, -0.75, 3.8, -0.6, fov=36), look("lily", S5, -0.75, 2.9, 0.2, fov=34, ft=S5 - 0.2)]),
    # SCENE 5 - street: follow the walk, then drift
    S("s5a", S5, [two(S5, "ryu", "lily", dist=8.0, fov=47, side=-1.5), two(S5 + 20, "ryu", "lily", dist=5.4, fov=42, side=1.0)], light="dusk"),
    S("s5b", S5 + 20, [look("lily", S5 + 20, -0.3, 3.8, -0.5, fov=37), look("lily", S6, -0.3, 3.0, 0.3, fov=35, ft=S6 - 0.2)], light="dusk"),
    # SCENE 6 - street: slow pull-back as she turns away
    S("s6", S6, [two(S6, "ryu", "lily", dist=5.4, fov=42, side=0.6), two(S7, "ryu", "lily", dist=7.2, fov=47, side=-1.2, ft=S7 - 0.2)], light="dusk"),
    # SCENE 7 - street: push-in on her confession, then on him
    S("s7a", S7, [look("lily", S7, -0.35, 4.0, -0.7, fov=37), look("lily", S7 + 16, -0.35, 2.8, 0.2, fov=33)], light="dusk"),
    S("s7b", S7 + 16, [look("ryu", S7 + 16, 0.1, 3.6, 0.5, fov=35), look("ryu", S8, 0.1, 2.9, -0.2, fov=33, ft=S8 - 0.2)], light="dusk"),
    # SCENE 8 - cafe: warm two-shot, slow pull-out to end
    S("s8a", S8, [two(S8, "ryu", "lily", dist=6.4, fov=44, side=-1.0), two(S8 + 19, "ryu", "lily", dist=4.6, fov=40, side=0.5)]),
    S("s8b", S8 + 19, [two(S8 + 19, "ryu", "lily", dist=4.6, fov=40), two(END, "ryu", "lily", dist=9.5, fov=49, dy=0.6, side=1.5)]),
]

scene = Scene(length=END, fps=30, shots=shots, world=world, animate=animate, cast=(ryu, lily),
              cues=[(29.3, "thump"), (S3 + 1, "click"), (S3 + 6, "chime"), (S5 + 1, "wind"),
                    (S6 + 2, "wind"), (S7, "chime")])

BUBBLES = [
    {"who": "ryu", "span": (S3 + 1.5, S3 + 6.5), "dx": 0.6, "items": [
        ("pizza", S3 + 2.0, (-0.4, 0.05)), ("pizza", S3 + 2.8, (0.1, -0.25)), ("pizza", S3 + 3.6, (0.45, 0.1)),
        ("pizza", S3 + 4.4, (-0.1, 0.3))]},
    {"who": "ryu", "span": (S7 + 16.5, S8 - 0.3), "dx": 0.55, "items": [("txt:loading...", S7 + 17.0, (0, 0))]},
]
