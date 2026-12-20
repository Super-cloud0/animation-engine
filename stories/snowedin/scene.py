"""What if you got snowed in with your crush?
One location: a cafe. The lights die, a candle is lit, snow buries the door, and Lily ends up asleep on your shoulder.
Voice track: 58.4s (voice.mp3). Beats taken from words.json."""

from math import sin, cos, pi
import numpy as np
from engine.scene import Scene
from engine.camera import Shot
from engine.characters import pose
from engine.characters.presets import CharacterSpec
from engine.core import V, rot, unit
from engine.environments import house

ryu = CharacterSpec("Ryu", "idol", "#f6cfae", "#141418", "#ffffff", hair="#f2f2f6", ratio=1.0, band=(0.96, 1.04))
lily = CharacterSpec("Lily", "idolf", "#ffd9c4", "#e9dcc4", "#2b2b30", hair="#f5cd5a", hat="#ff9fc0",
                     mouth="#e0507a", ratio=1.05, band=(1.01, 1.09))

HEAD = 2.85
TABLE = V(0.05, 0, 0.35)
RYU_STAND, LILY_STAND = V(-0.85, 0, 0.3), V(0.95, 0, 0.35)      # early: across the little table
RYU_SIT, LILY_SIT = V(-0.5, 0, 1.4), V(0.25, 0, 1.45)          # later: side by side on a bench, facing the window

SIT_AT = 28.8      # "she sits right next to you"
SLEEP_AT = 42.0    # "falls asleep on your shoulder"


def seg(t):
    return "stand" if t < SIT_AT else "sit"


def candle_lit(t):
    return t >= 15.6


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
    # snow piled against the window outside (buried door look)
    m.shape(V(0.3, 1.0, -2.1), [2.4, 2.1, 1.6, 0.9, 0.2], [0, 0.4, 0.9, 1.3, 1.6], 42, n=11)
    # tall round table + two cups + flower
    m.rod(TABLE, TABLE + V(0, 1.85, 0), 0.06, 35)
    m.shape(TABLE + V(0, 1.85, 0), [0.62, 0.62, 0.01], [0, 0.07, 0.07], 10, n=33)
    for d in (-1, 1):
        cup = TABLE + V(d * 0.32, 1.92, 0.05)
        m.shape(cup, [0.09, 0.1, 0.11, 0.115, 0.01], [0, 0.06, 0.16, 0.22, 0.22], 13, n=14)
    # a bench by the window where they sit later
    m.box(V(-0.1, 0.9, 1.75), V(2.6, 0.18, 0.7), 10)
    m.box(V(-0.1, 1.55, 2.05), V(2.6, 1.1, 0.14), 47, 0.4)
    for bx in (-1.3, 1.1):
        m.box(V(bx, 0.45, 1.75), V(0.16, 0.9, 0.6), 10)
    # pendant lamp (goes dark)
    m.rod(TABLE + V(0, 4.4, 0), TABLE + V(0, 7, 0), 0.02, 35)
    m.shape(TABLE + V(0, 4.1, 0), [0.01, 0.42, 0.36, 0.1, 0.01], [0, 0.0, 0.18, 0.32, 0.33], 35, n=21)
    for k, x in enumerate(range(-12, 14, 8)):
        house(m, V(x, 0, -11 - (k % 2)), w=7, h=6 + (k % 3), c=0.2 + 0.2 * (k % 3), shop=k % 2 == 0)


def world(m):
    cafe(m)


def ryu_face(t):
    for a, b, e in [(0, 9.1, "surprised"), (9.1, 12.7, "surprised"), (12.7, 15.6, "determined"),
                    (15.6, 22.6, "smile"), (22.6, 28.8, "determined"), (28.8, 31.2, "surprised"),
                    (31.2, 35.8, "blush"), (35.8, 42.0, "smile"), (42.0, 52.8, "blush"),
                    (52.8, 58.5, "smile")]:
        if a <= t < b:
            return e
    return "smile"


def lily_face(t):
    if 9.1 <= t < 11.0:
        return "smile"
    if 22.6 <= t < 24.5:                    # shivers
        return "sad"
    if t >= SLEEP_AT:                        # asleep (peaceful closed eyes)
        return "squint"
    for a, b, e in [(0, 9.1, "blush"), (24.5, 35.8, "blush"), (35.8, SLEEP_AT, "blush")]:
        if a <= t < b:
            return e
    return "smile"


def head_pos(name, t):
    s = seg(t)
    if name == "ryu":
        base = RYU_STAND if s == "stand" else RYU_SIT
    else:
        base = LILY_STAND if s == "stand" else LILY_SIT
    return np.array(base) + np.array([0, HEAD, 0.08])


def animate(m, t):
    s = seg(t)
    br = 0.04 * sin(t * 2.1)
    shiver = 0.05 * sin(t * 26) if 22.6 < t < 24.2 else 0.0
    if s == "stand":
        pose(m, t, ryu, RYU_STAND, yaw=0.7, turn=-0.1, nod=-0.04 + br * 0.3, expression=ryu_face(t), id="ryu")
        pose(m, t, lily, LILY_STAND, yaw=-0.7, turn=-0.1, nod=-0.05 + shiver, lean=shiver,
             expression=lily_face(t), id="lily")
    else:
        # sitting side by side, both facing the window (+z), lower to read as seated
        sink = 0.5
        settle = min(1.0, max(0.0, (t - SIT_AT) / 1.0))
        pose(m, t, ryu, RYU_SIT, yaw=0.0, turn=0.0, nod=-0.05 + br * 0.3, bob=-sink * settle,
             expression=ryu_face(t), id="ryu")
        sleep = min(1.0, max(0.0, (t - SLEEP_AT) / 1.5))
        lean = 0.1 + 0.42 * sleep                 # tips her head onto his shoulder
        pose(m, t, lily, LILY_SIT, yaw=0.0, turn=-0.15 * sleep, nod=-0.05 - 0.1 * sleep, bob=-sink * settle,
             lean=lean, expression=lily_face(t), id="lily")
    # candle flame on the table once lit
    if candle_lit(t):
        fl = 1 + 0.12 * sin(t * 17) + 0.08 * sin(t * 29)
        m.ball(TABLE + V(0.0, 1.98, 0.18), (0.05 * fl, 0.09 * fl, 0.05 * fl), 46, n=8, m=6)
        m.rod(TABLE + V(0, 1.9, 0.18), TABLE + V(0, 1.95, 0.18), 0.03, 13)


def face(name, t):
    return head_pos(name, t) + np.array([0, -0.05, 0])


def look(name, t, yaw, dist, side=0.0, dy=-0.1, fov=38, at=None, ft=None):
    f = rot(yaw) @ V(0, 0, 1)
    sv = rot(yaw) @ V(1, 0, 0)
    p = face(name, ft if ft is not None else t)
    return (at if at is not None else t, tuple(p + f * dist + sv * side + V(0, dy, 0)), tuple(p), fov)


def two(t, a, b, dist=5.2, fov=42, dy=-0.2, yaw=0.0):
    pa, pb = face(a, t), face(b, t)
    mid = (pa + pb) / 2
    fwd = rot(yaw) @ V(0, 0, 1)
    return (t, tuple(mid + fwd * dist + V(0, dy, 0)), tuple(mid + V(0, -0.1, 0)), fov)


def S(name, a, keys, light="night", **kw):
    return Shot(name, a, keys, light=light, shadow=((keys[0][2][0], 0, keys[0][2][2]), 14),
                sd=kw.get("sd", 0.25), fast=kw.get("fast", ()))


shots = [
    # dark reveal: both at the table, lights just died
    S("dark", 0.0, [two(0.0, "ryu", "lily", dist=5.4, fov=44, yaw=0.0), two(9.1, "ryu", "lily", dist=4.6, fov=42)]),
    S("stuck", 9.1, [look("lily", 9.1, -0.7, 3.2, -0.15, fov=35), look("lily", 12.7, -0.7, 2.9, -0.15, fov=34)]),
    S("calm", 12.7, [look("ryu", 12.7, 0.7, 3.2, 0.15, fov=36), look("ryu", 15.6, 0.7, 2.9, 0.15, fov=35)]),
    # candle lit — warm two-shot
    S("candle", 15.6, [two(15.6, "ryu", "lily", dist=4.8, fov=42), two(22.6, "ryu", "lily", dist=4.2, fov=40)]),
    S("shiver", 22.6, [look("lily", 22.6, -0.7, 3.0, -0.15, fov=35), look("lily", 24.2, -0.7, 2.8, -0.15, fov=34)]),
    S("jacket", 24.2, [look("ryu", 24.2, 0.7, 3.2, 0.15, fov=37), look("ryu", 28.8, 0.7, 2.9, 0.15, fov=36)]),
    # she sits beside you — side-by-side on the bench
    S("sit", 28.8, [two(28.8, "ryu", "lily", dist=5.0, fov=44, dy=-0.1), two(35.8, "ryu", "lily", dist=4.4, fov=42, dy=-0.1)]),
    S("snowfall", 35.8, [two(35.8, "ryu", "lily", dist=5.4, fov=46, dy=-0.1), two(42.0, "ryu", "lily", dist=4.4, fov=42, dy=-0.1)]),
    # asleep on your shoulder — tight on the two heads
    S("asleep", 42.0, [two(42.0, "ryu", "lily", dist=3.8, fov=40, dy=-0.05), two(52.8, "ryu", "lily", dist=3.4, fov=38, dy=-0.05)]),
    # morning: light returns, pull back
    S("morning", 52.8, [two(52.8, "ryu", "lily", dist=4.2, fov=42, dy=-0.1), two(58.5, "ryu", "lily", dist=7.5, fov=48, dy=0.4)], light="dawn"),
]

scene = Scene(length=58.5, fps=30, shots=shots, world=world, animate=animate, cast=(ryu, lily),
              cues=[(1.1, "click"), (15.6, "match"), (22.9, "wind"), (28.8, "cloth"), (41.0, "chime"), (52.8, "birds")])

BUBBLES = [
    {"span": (0.9, 3.0), "screen": 0.2, "text": "THE LIGHTS WENT OUT"},
    {"span": (3.3, 6.5), "screen": 0.2, "text": "SNOWED IN. JUST YOU TWO."},
    {"who": "ryu", "span": (12.9, 15.4), "dx": 0.6, "items": [("txt:stay calm", 13.2, (0, 0))]},
    {"who": "ryu", "span": (46.8, 51.5), "dx": 0.55, "items": [("txt:don't move", 47.1, (0, 0))]},
    {"span": (55.5, 58.5), "screen": 0.8, "text": "NEITHER WANTED TO LEAVE"},
]
