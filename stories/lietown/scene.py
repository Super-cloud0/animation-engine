"""In This Town, Every Lie Makes Your House Grow - vertical Short, about 84 seconds."""
import json
import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import people as P  # noqa: E402
import sets as Z  # noqa: E402
from acting import HAND, WORDS, Actor, kf  # noqa: E402
from city import HALL, HOME  # noqa: E402
from sets import AT, K, ST  # noqa: E402

from engine.camera import Shot  # noqa: E402
from engine.core import V, ease, lerp, roll, rot, sat, tilt  # noqa: E402
from engine.scene import Scene  # noqa: E402

M = json.loads((HERE / "marks.json").read_text())
a_ = lambda k: M[k][0]
z_ = lambda k: M[k][1]
W = lambda k, w: next(q["s"] for q in WORDS if q["w"].lower().startswith(w) and q["s"] >= a_(k) - .06)
DROP, END, BEAT = a_("drop"), a_("end"), M["beat"][0]
B = lambda n: DROP + n * BEAT
FPS = 60
CUT = lambda n: (round(B(n) * FPS) - .6) / FPS                    # just before the first frame of the shot that starts on beat n
Y = .04
N = P.NPCS
SHOTS = []


def hall_floor(x, z):
    if abs(x) > .95:
        return .28 if 39.85 < z < 40.25 else .54 if 40.25 <= z < 40.65 else .80 if z >= 40.65 else .005
    return .075 if z < 39.45 else .335 if z < 39.85 else .595 if z < 40.25 else .855 if z < 40.6 else .925


# ================= when buildings change =================
g_big, g_hun, g_tow, g_down, g_one = W("big", "hundred"), a_("hundred") + .25, W("shot", "shot"), z_("know") + .12, z_("delicious") + .30


def liar_n(t):
    if t < W("small", "one"):
        return 3 + sat((t - W("rule", "grows")) / .20)
    if t < g_big:
        return 4 + sat((t - W("small", "floor")) / .20)
    if t < a_("mayor"):
        return 5 + 35 * ease(0, 1, (t - g_big) / 1.15) ** 1.25
    return 5


def home_n(t):
    if t < g_hun:
        return 0
    if t < g_down:
        u = sat((t - g_hun) / 1.55)
        return 42 * u ** 1.7
    if t < g_one:
        u = sat((t - g_down) / .88)
        return 42 * (1 - u ** 1.8)
    if t < DROP:
        return sat((t - g_one) / .16)
    b = (t - DROP) / BEAT
    return 1 + np.floor(b) + sat((b % 1) / .35)


def tower_n(t):
    return 30 + 26 * ease(0, 1, (t - g_tow) / 1.35) ** 1.2 if t > g_tow else 30


t_fall = a_("crack") + 1.20
bend_ = lambda t: 0.012 * ease(a_("crack") + .7, t_fall, t) + .028 * max(0, t - t_fall) ** 1.6
fall_ = lambda t: max(0, t - t_fall - .55)

# ================= cast =================
t0 = a_("rule")
baker = Actor(N[0], 1, pos=(-7.15, Y, -3.55), yaw=[(0, .75)], nod=[(0, -.05)], turn=[(0, 0), (1.4, .25), (W("rule", "grows") + .15, -.8, .25)],
              face=[(0, "smile+talk"), (W("rule", "grows"), "surprised")], L=[(0, "open"), (.55, "chest", .25), (1.2, "open", .25), (1.75, "hips"), (2.55, "head", .2)], R=[(0, "point"), (.7, "open", .25), (1.5, "point", .25), (2.55, "rest", .2)],
              bank=[(0, 0), (.6, .05), (1.3, -.05)], jump=[(W("rule", "grows") + .02, W("rule", "grows") + .30, .16)])
rep0 = Actor(N[1], 4, pos=(-5.85, Y, -3.15), yaw=[(0, -1.05)], turn=[(0, 0), (W("rule", "grows") + .10, -.55, .25)], nod=[(0, .05), (W("rule", "grows") + .1, -.45, .25)],
             face=[(0, "smile"), (W("rule", "grows") + .05, "surprised")], L=[(0, "chest"), (2.5, "face", .22)], R=[(0, "belly"), (2.5, "face", .25)])
skater = Actor(N[7], 2, pos=(-7.0, Y, -3.4), yaw=[(0, .25)], face=[(0, "smile+talk"), (W("small", "floor"), "squint"), (W("small", "floor") + .5, "sad")], R=[(0, "chest"), (3.9, "head", .25)], L=[(0, "phone")],
               nod=[(0, 0), (W("small", "floor") + .05, .18, .15), (W("small", "floor") + .45, 0)], bob=[(0, 0), (W("small", "floor") + .02, -.14, .10), (W("small", "floor") + .35, 0, .25)], turn=[(0, .1), (4.45, -.5, .25)])
mayor0 = Actor(P.MAYOR, 3, pos=(0, .925, 41.35), yaw=[(0, pi)], face=[(0, "smile")], nod=[(0, -.12), (9.2, -.18)], L=[(0, "rest"), (9.2, "wide", .5)], R=[(0, "rest"), (9.2, "wide", .5)], lean=[(0, 0), (9.2, -.06, .5)])
dad1 = Actor(P.DAD, 5, pos=(-1.00, Y, -2.38), yaw=[(0, .12)], face=[(0, "smile")], L=[(0, "rest"), (a_("one") - .05, "wave", .25), (a_("never") + .5, "rest")], R=[(0, "rest"), (a_("never") + .4, "hips")], bank=[(0, 0), (a_("one"), .06), (a_("never") + .4, -.02)])
ryu1 = Actor(P.RYU, 6, pos=(.38, Y, -2.32), yaw=[(0, -.12)], face=[(0, "smile"), (a_("laughs"), "sad")], turn=[(0, 0), (a_("one") + .2, -.5), (a_("laughs") + .1, .3)], L=[(0, "rest")], R=[(0, "rest"), (a_("one") + .3, "hips")])
JEER = [(-1.5, 1.6, 0, .9), (-.35, 2.0, 5, .15), (.85, 1.7, 7, -.35), (1.9, 1.9, 1, -.8), (-2.5, 2.5, 6, .9), (.25, 3.1, 3, 0)]
jeer = [Actor(N[i], 7 + j, pos=(x, 0, z - .2), yaw=[(0, pi + y * .6)], turn=[(0, 0), (13.4 + .1 * j, .5 if j % 2 else -.5)], laugh=[(0, 0), (a_("laughs") + .1 + .07 * j, 1)], face=[(0, "smile"), (a_("laughs") + .1 + .06 * j, "laugh")],
              R=[(0, "rest"), (a_("laughs") + .15 + .05 * j, "point" if j % 2 == 0 else "belly", .3)], L=[(0, "rest"), (a_("laughs") + .3, "belly" if j % 2 == 0 else "hips", .3)]) for j, (x, z, i, y) in enumerate(JEER)]

# --- kitchen
RS, DS = K + V(-1.05, 0, .06), K + V(1.05, 0, .06)
tq, tw, ty, tm = a_("dadq"), a_("why"), a_("you"), a_("mother")
ts, th, tl, te = a_("shaking"), a_("hundred"), a_("lied"), a_("ever")
ryu2 = Actor(P.RYU, 6, pos=RS, yaw=[(0, 1.02)], sit=[(0, 1)], face=[(0, "smile"), (16.6, "neutral"), (tw, "sad"), (ty + .3, "neutral"), (ts, "surprised"), (tl - .1, "sad")],
             turn=[(0, 0), (a_("birthday") + .5, .15), (16.7, .42, .4), (ts + .1, -.4, .2), (ts + .5, .5, .2), (tl - .1, .35)], nod=[(0, .02), (a_("birthday") + .3, .16), (16.6, .05), (tl, .12), (te + .3, .22, .6)],
             lean=[(0, 0), (tw - .1, .12), (ty, .08), (ts, -.08, .15), (tl - .1, .05)], R=[(0, "spoon"), (16.0, "table"), (tw + .45, "chest"), (ty, "table"), (ts, "wide", .2), (tl - .1, "table")], L=[(0, "bowl"), (tw, "table"), (ts, "wide", .2), (tl - .1, "table")],
             shake=[(0, 0), (ts, 1), (tl - .15, 0)])
dad2 = Actor(P.DAD, 5, "dad", pos=DS, yaw=[(0, -1.02)], sit=[(0, 1)], face=[(0, "smile"), (tw + .45, "surprised"), (ty - .05, "sad"), (ts, "surprised"), (tl - .1, "sad")],
             turn=[(0, 0), (16.7, -.35), (ty + .15, .42, .25), (ty + .9, -.1, .3), (tm + .55, .50, .3), (ts, -.4, .15), (tl - .1, .25)], nod=[(0, .05), (15.6, .1), (16.8, 0), (ty + .1, .16), (tm, .0), (tm + .6, .20), (ts, -.15, .15), (tl, .34, .5)],
             lean=[(0, .02), (ty, -.06), (tl, .14, .5)], R=[(0, "spoon"), (tw + .5, "bowl"), (ty + .2, "head", .3), (tm + .2, "throat", .3), (ts, "wide", .2), (tl - .1, "table")], L=[(0, "bowl"), (ts, "wide", .2), (tl - .1, "table")], shake=[(0, 0), (ts, 1), (tl - .15, 0)])
town1 = [Actor(N[i], 20 + j, pos=(x, 0 if z > -1 else Y, z), yaw=[(0, y)], face=[(0, "neutral"), (g_hun + .1, "surprised")], turn=[(0, .4), (g_hun + .05 * j, 0, .2)], nod=[(0, 0), (g_hun + .2 + .05 * j, -.62, .5)], R=[(0, "rest"), (g_hun + .3, ("head", "point", "face")[j % 3], .3)], L=[(0, "rest"), (g_hun + .35, ("head", "rest", "face")[j % 3], .3)],
               move=[(g_hun + .5, g_hun + 1.2, (x, 0, z + .7))]) for j, (x, z, i, y) in enumerate(((-1.7, 1.2, 1, pi + .15), (-.5, 1.7, 3, pi), (.8, 1.3, 7, pi - .1), (1.9, 1.9, 6, pi - .3), (-2.6, 2.1, 4, pi + .3)))]
# --- running up, the attic
tr, to, tb, tn, tg, tsg = a_("ran"), a_("room"), a_("basket"), a_("note"), a_("rid"), a_("signed")
ryu3 = Actor(P.RYU, 6, pos=ST + V(1.0, 0, 0), yaw=[(0, pi / 2)], floor=Z.stair_y, move=[(tr - .5, tr + 1.7, ST + V(9.4, 0, 0), 1)], face=[(0, "surprised")], lean=[(0, .10)], nod=[(0, -.1)])
ryu4 = Actor(P.RYU, 6, pos=AT + V(-.2, 0, 3.6), yaw=[(0, pi)], move=[(to - .3, to + .85, AT + V(-.1, 0, 1.25))], face=[(0, "surprised"), (tb, "sad")], turn=[(0, .5), (to + .3, -.5, .4), (to + .7, 0, .3)], nod=[(0, 0), (to + .7, .25)], L=[(0, "rest"), (to + .1, "wide", .3), (to + .6, "rest", .3)])
hold_note = lambda t: AT + V(-.02, 1.60, .98) + V(0, .02 * sin(t * 2), 0)
ryu5 = Actor(P.RYU, 6, pos=AT + V(0, 0, .38), yaw=[(0, 0)], face=[(0, "sad"), (tsg - .05, "surprised"), (tsg + .55, "determined")], nod=[(0, .30), (tsg + .5, .05, .25)], turn=[(0, 0)], lean=[(0, .06), (tsg + .5, 0)],
             R=[(0, "chin"), (tsg + .45, "chest", .25)], L=[(0, "chin"), (tsg + .45, "chest", .25)], bob=[(0, 0), (tsg + .1, .02)])
# --- the square
twk, tar, tby = a_("walked"), a_("are"), a_("boy")
ryu6 = Actor(P.RYU, 6, pos=(0, 0, 31.0), yaw=[(0, 0)], floor=hall_floor, move=[(twk - .5, twk + 2.05, (0, 0, 37.0))], face=[(0, "determined")], nod=[(0, 0), (tar - .1, -.28, .3)], lean=[(0, 0), (tar, .10, .2)],
             R=[(0, "rest"), (tar + .02, "point", .22), (z_("are") + .5, "rest", .4)], L=[(0, "fist"), (.1, "rest")])
tsh, tsy, tgv, tmc, tri, tnm = a_("shot"), a_("say"), a_("give"), a_("mic"), a_("right"), a_("notmy")
ttu, twa, tdi, tin, ttr, tra, tcr = a_("turned"), a_("waiting"), a_("didnt"), a_("inch"), a_("truth"), a_("raised"), a_("crack")
mayor1 = Actor(P.MAYOR, 3, "mayor", pos=(0, .925, 41.50), yaw=[(0, pi), (tsy - .3, pi - .75, .3), (tmc, pi - .35)], turn=[(0, 0), (tar + .4, .0), (tby + .8, .35, .5), (tby + 1.9, -.25, .5), (tsh + .3, 0), (tsy - .2, -.35, .3), (tgv + .6, .15, .5), (tgv + 1.2, -.35, .3), (tnm + .1, .0)],
               nod=[(0, -.05), (tar + .5, .16), (tby + .5, .0), (tsh, .05), (tsy - .2, .28, .3), (tgv + .3, .18), (tmc + .3, .0), (ttu + .3, -.1), (tcr + .6, -.4, .3)], lean=[(0, 0), (tsy - .3, .22, .35), (tgv + .8, .28), (tmc, -.04, .4), (tcr + .7, -.1)],
               face=[(0, "smile"), (tar, "surprised"), (tby - .15, "smile"), (tsh + .3, "surprised"), (tsy - .3, "determined"), (tgv, "smile"), (tnm - .1, "smile"), (tdi - .1, "surprised"), (ttr, "sad"), (tcr + .5, "surprised")],
               L=[(0, "lectern"), (tby + .1, "open", .3), (tby + 1.5, "chest", .4), (tsh, "lectern"), (tsy - .3, "chin", .35), (tgv, "open", .3), (tmc + .1, "hips"), (tcr + .6, "head", .2)],
               R=[(0, "lectern"), (tby + .3, "chest", .3), (tby + 1.3, "open", .35), (tsh, "lectern"), (tsy - .3, "rest", .3), (tgv + .2, "offer", .35), (tmc + .1, "hips"), (tcr + .6, "head", .2)], shake=[(0, 0), (tcr + .6, .7)])
UP = V(1.22, .80, 41.05)
micpos = lambda t: ryu7.head(t) + V(-.10, -.34, -.62)
ryu7 = Actor(P.RYU, 6, pos=UP, yaw=[(0, pi + .85), (tmc - .1, pi + .15, .35), (tra + .6, pi - .05, .4)], turn=[(0, .1), (tsy + 1.2, -.1), (tgv + .9, .25), (tri + .1, -.35, .3), (tnm - .1, .0, .25), (ttu, .0)], nod=[(0, -.16), (tgv + 1.0, .12, .4), (tmc + .4, 0, .3), (tri + .5, .08), (tnm + .3, -.04), (ttr, .02)],
             face=[(0, "determined"), (tgv + .5, "neutral"), (tmc, "determined"), (tnm + .95, "neutral"), (tra - .1, "smile")], R=[(0, "rest"), (tmc + .05, "mic", .3), (ttr + .15, "miclow", .45)], L=[(0, "rest"), (tri + .05, "open", .3), (tri + .5, "rest"), (tra + .3, "chest", .5)], lean=[(0, 0), (tnm, .07, .2), (tnm + .7, 0)])
ryu7.voice = tuple((a, b) for a, b in __import__("acting").SPOKEN["ryu"] if tri - .05 < a < z_("notmy"))
CROWD = [(x, z - 1.6) for x, z in [(-1.75, 36.0), (1.80, 35.8), (-2.75, 35.3), (2.85, 35.1), (-1.9, 34.4), (1.95, 34.2), (-3.0, 33.7), (3.1, 33.6), (-1.65, 32.9), (1.7, 32.6), (-2.7, 32.2), (2.8, 31.9), (-1.9, 31.1), (1.95, 30.9)]]
crowd = []
for j, (x, z) in enumerate(CROWD):
    w = .06 * (j % 5)
    look = (N + [P.npc(40 + i) for i in range(8)])[(j * 5 + 2) % 16]
    crowd.append(Actor(look, 30 + j, pos=(x, 0, z), yaw=[(0, 0), (twk + .5 + w, -.25 * np.sign(x), .3), (tar - .2, 0, .4), (ttu + .10 + w, pi if j % 2 else -pi, .62), (tra + .2 + w, 0, .7)],
                       turn=[(0, .2 if j % 2 else -.2), (twk + .3 + w, -.9 * np.sign(x), .3), (tar - .1 + w, 0, .3), (tby + 1 + w, .4 * (-1) ** j)], nod=[(0, -.12), (g_tow + .1 + w, -.62, .35), (tsy, -.15), (twa + w, -.42, .4), (tdi, -.35), (tra + .2, -.15), (tcr + .8, -.55, .3)],
                       face=[(0, "neutral"), (tar + .25 + w, "surprised"), (tby + .2, "neutral"), (g_tow + .1 + w, "surprised"), (tsy + .2, "neutral"), (tnm + .6 + w, "surprised"), (twa + w, "neutral"), (tin + w, "surprised"), (tra + w, "smile"), (tcr + .7, "surprised")],
                       R=[(0, "rest"), (tar + .3 + w, "face" if j % 3 == 0 else "rest", .25), (tby + .5, "rest"), (g_tow + .25 + w, ("point", "head", "face")[j % 3], .28), (tsy, "rest"), (tcr + .8 + w, "head" if j % 2 else "wide", .25)], L=[(0, "rest"), (g_tow + .3 + w, ("rest", "head", "face")[j % 3], .28), (tsy, "rest"), (tcr + .85 + w, "head", .25)],
                       jump=[(tar + .28 + w, tar + .5 + w, .10), (g_tow + .1 + w, g_tow + .32 + w, .12)]))
    if tcr:
        crowd[-1].k["move"] = [(t_fall + .5 + w, t_fall + 2.4 + w, (x * 3.2, 0, z - 6), 1)]
dad3 = Actor(P.DAD, 5, pos=(-.45, 0, 27.0), yaw=[(0, 0)], face=[(0, "sad"), (tra + .5, "smile")], nod=[(0, .16), (tra - .1, -.08, .5)], R=[(0, "chest"), (tra + .75, "face", .4)], L=[(0, "belly"), (tra + .5, "chest", .4)], shut=((tra + 1.0, tra + 1.45),))
# --- evening steps
tso, til, tkn = a_("sorry"), a_("ilied"), a_("know")
PORCH = HOME + V(0, 0, 3.05)
dad4 = Actor(P.DAD, 5, "dad", pos=PORCH + V(-.62, 0, .34), yaw=[(0, .22)], sit=[(0, 1.55)], face=[(0, "sad"), (tkn + .3, "surprised"), (g_down + .9, "smile")], nod=[(0, .34), (tso + .2, .16), (til, .30), (tkn + .2, .0)], turn=[(0, .1), (tso + .5, .55, .4), (til + .3, .2), (tkn + .1, .6, .3), (g_down + .1, .1, .2)], R=[(0, "belly"), (til, "chest"), (g_down + .05, "head", .2), (g_down + 1.0, "lectern")], L=[(0, "belly"), (g_down + .05, "head", .2), (g_down + 1.0, "belly")], shake=[(0, 0), (g_down, 1), (g_down + .88, 0)], jump=[(g_down + .88, g_down + 1.16, .22)])
ryu8 = Actor(P.RYU, 6, pos=PORCH + V(.62, 0, .34), yaw=[(0, -.22)], sit=[(0, 1.5)], face=[(0, "neutral"), (tkn - .05, "smile"), (g_down, "squint"), (g_down + .9, "laugh")], nod=[(0, .2), (tkn, .05)], turn=[(0, -.15), (tso + .7, -.5, .4), (g_down + .1, 0, .2), (g_down + 1.0, -.5)], L=[(0, "belly"), (tkn - .05, lambda t: dad4.head(t) + V(.30, -.52, -.12), .4), (g_down + .05, "head", .2), (g_down + 1.0, "belly")], R=[(0, "belly"), (g_down + .05, "head", .2), (g_down + 1.0, "belly")], shake=[(0, 0), (g_down, 1), (g_down + .88, 0)], jump=[(g_down + .88, g_down + 1.14, .2)])
ryu8.voice = tuple((a, b) for a, b in __import__("acting").SPOKEN["ryu"] if tkn - .05 < a < z_("know"))
# --- supper
tsoo, tsp, tde, tbi = a_("so"), a_("soup"), a_("delicious"), a_("bitch")
ryu9 = Actor(P.RYU, 6, pos=RS, yaw=[(0, 1.02)], sit=[(0, 1)], face=[(0, "smile"), (tsp + .3, "surprised"), (tde - .05, "smile"), (g_one, "squint"), (tbi + .2, "surprised")], turn=[(0, .1), (tsoo + .5, .4, .4), (tde + .35, -.35, .3), (g_one + .05, 0, .15)], nod=[(0, .15), (tsoo + .6, 0), (tde + .35, .1), (g_one, .2, .1)],
             R=[(0, "bowl"), (tsoo + .1, "spoon", .4), (tde - .05, "bowl", .3), (tde + .2, "up", .3), (g_one + .05, "head", .2)], L=[(0, "bowl"), (g_one + .05, "head", .2)], shake=[(0, 0), (g_one, 1), (g_one + .35, 0)])
ryu9.voice = tuple((a, b) for a, b in __import__("acting").SPOKEN["ryu"] if tde - .05 < a < z_("delicious"))
dad5 = Actor(P.DAD, 5, "dad", pos=DS, yaw=[(0, -1.02), (tbi - .28, -.60, .3)], sit=[(0, 1)], face=[(0, "smile"), (g_one + .02, "surprised"), (tbi - .05, "determined")], turn=[(0, -.2), (tsoo + .2, -.4), (g_one + .1, 0, .15), (tbi - .28, .0, .3)], nod=[(0, .05), (g_one + .05, -.3, .15), (tbi - .1, .12, .3)],
             lean=[(0, .06), (tsp, .12), (tbi - .1, .02, .2), (tbi + 1.2, .20, .5)], R=[(0, "table"), (tsp, "open", .3), (tde, "table"), (g_one + .05, "head", .2), (tbi - .1, "table", .2), (tbi + .3, "point", .3)], L=[(0, "bowl"), (g_one + .05, "wide", .2), (tbi - .1, "table", .2)], shake=[(0, 0), (g_one, 1), (g_one + .35, 0), (tbi + 1.3, .35, .6)])
# --- the edit
E0 = V(0, Y, -2.38)
dadE = Actor(P.DAD, 5, pos=E0, yaw=[(0, 0)], face=[(0, "determined")], nod=[(0, .16), (B(2), .06, .1), (B(8), .10, .1), (B(14), -.05, .1), (B(16), .20, .3)], L=[(0, "rest"), (CUT(8), "cross", .01), (CUT(14), "wide", .01), (CUT(16), "rest", .01)], R=[(0, "rest"), (CUT(8), "cross2", .01), (CUT(14), "wide", .01), (CUT(16), "rest", .01)],
             bob=[(0, 0)] + [(B(i), -.07 if i % 2 == 0 else .03, .16) for i in range(20)], turn=[(0, 0), (B(2), .0), (B(8), 0)] + [(B(16 + i), (.10, -.10)[i % 2], .2) for i in range(4)])
dadW = Actor(P.DAD, 5, pos=E0 + V(0, 0, 0), yaw=[(0, 0)], move=[(B(2) - .4, B(5.4), (0, 0, -.6)), (B(10) - .4, B(13), (0, 0, 2.0))], face=[(0, "determined")], nod=[(0, .14)], floor=lambda x, z: Y if z < -2.05 else -.07)
ryuE = Actor(P.RYU, 6, pos=V(.9, -.07, .8), yaw=[(0, pi - .25)], face=[(0, "surprised")], L=[(0, "head")], R=[(0, "head")], shake=[(0, .8)], lean=[(0, -.10)], nod=[(0, -.1)])


crowdE = [Actor((N + [P.npc(40 + i) for i in range(8)])[(j * 5 + 1) % 16], 60 + j, pos=(x, -.07 if z < 5.2 else 0, z), yaw=[(0, pi - .12 * x)], face=[(0, "surprised")], shake=[(0, .25)], nod=[(0, -.12)], L=[(0, ("head", "face", "rest")[j % 3])], R=[(0, ("head", "face", "point")[(j + j // 3) % 3])],
                jump=[(B(12), B(12.7), .12), (B(13), B(13.7), .16)]) for j, (x, z) in enumerate(((-1.55, 5.6), (-.35, 5.9), (.85, 5.6), (2.0, 5.9), (-2.7, 6.0), (-.95, 7.0), (.25, 7.1), (1.45, 7.0), (-2.1, 7.2)))]


def too_near(s, a):
    """A bystander right in front of the lens would only be a coloured blur."""
    x, _, z = a.k["pos"]
    return any(np.hypot(x - e[0], z - e[2]) < 2.6 for e in EYES[s])


def draw(m, t, *actors):
    for a in actors:
        a.draw(m, t)


def animate(m, t):
    s = m.shot
    where = PLACE[s]
    if where in ("street", "hall", "edit"):
        Z.liar(m, t, liar_n(t))
        shake = ease(ts, ts + .2, t) * (1 - ease(g_hun + 1.5, g_hun + 1.8, t)) + (ease(g_down, g_down + .1, t) * (1 - ease(g_down + .85, g_down + .95, t))) + (ease(g_one, g_one + .02, t) * (1 - ease(g_one + .2, g_one + .4, t)))
        hop = .5 * max(0, sin(pi * sat((t - g_down - .88) / .22))) if t > g_down else 0
        Z.home(m, t, home_n(t), shake, hop)
        f = fall_(t) if t < a_("sorry") - .1 else 0
        if t < a_("sorry") - .1:
            Z.tower(m, t, tower_n(t), bend_(t), f, .8 * ease(tcr + .5, tcr + .8, t) + .9 * (g_tow < t < g_tow + 1.4))
    if s in ("s_rule",):
        draw(m, t, baker, rep0)
        g = W("rule", "grows")
        Z.dust(m, V(-8.6, 8.2, -5.4), (t - g) / .8, 2.2)
    elif s == "s_small":
        draw(m, t, skater); Z.dust(m, V(-8.6, 10.8, -5.4), (t - W("small", "floor")) / .8, 2.2)
    elif s in ("s_big", "s_hide"):
        if s == "s_big":
            draw(m, t, Actor(N[7], 2, pos=(-6.9, Y, -3.3), yaw=[(0, pi + .3)], nod=[(0, -.5)], face=[(0, "surprised")], L=[(0, "head")], R=[(0, "head")]), Actor(N[3], 9, pos=(-5.8, Y, -2.9), yaw=[(0, pi + .6)], nod=[(0, -.55)], R=[(0, "point")]))
        for i, (x, y, z, r) in enumerate(((-20, 66, -14, 3.0), (2, 82, -22, 3.6), (-14, 97, 2, 2.4))):
            Z.city.cloud(m, V(x + .3 * t, y, z), r, i)
    elif s in ("s_mayor", "s_mayor2"):
        draw(m, t, mayor0)
        for i, (x, z) in enumerate(CROWD[:10]):
            if any(np.hypot(x - e[0], z - e[2]) < 2.6 for e in EYES[s]):
                continue
            draw(m, t, Actor((N + [P.npc(40 + k) for k in range(8)])[(i * 5 + 2) % 16], 30 + i, pos=(x, 0, z), yaw=[(0, 0)], nod=[(0, -.3)], R=[(0, "cheer" if i % 2 else "clap" if False else "rest")], L=[(0, "cheer" if i % 3 == 0 else "rest")]))
    elif s in ("s_one", "s_never"):
        draw(m, t, dad1, ryu1)
    elif s == "s_laughs":
        draw(m, t, *jeer)
    elif where == "kitchen":
        late = t > 60
        sw = (ease(ts, ts + .3, t) * (1 - ease(tl - .1, tl + 1.2, t)) if not late else ease(g_one, g_one + .1, t) * (1 - ease(g_one + .5, g_one + 1.4, t)))
        Z.lampshade(m, t, .5 * sw)
        jj = V(0, .02 * abs(sin(t * 47)), 0) * sw
        BL = [K + V(s * .573, 1.105, .353) + jj for s in (-1, 1)]
        for q in BL:
            Z.soup(m, q, t, .9)
        if not late:
            Z.cake(m, K + V(0, 1.105, -.28) + jj, t)
        draw(m, t, *((ryu9, dad5) if late else (ryu2, dad2)))
        for A, q in zip((ryu9, dad5) if late else (ryu2, dad2), BL):                      # spoons: in the hand or in the bowl
            S = A.state(t)
            h, d = A.hand(1, t, S), A.frames(S)[1]
            if np.linalg.norm(h - (A.frames(S)[2] + d @ V(*HAND["spoon"]))) < .10:
                mouth = A.head(t) + P.rot(S["yaw"] + S["turn"]) @ tilt(S["nod"]) @ V(0, -.17, .47)
                Z.spoon(m, h - (mouth - h) * .25, h + (mouth - h) * .92)
            else:
                Z.spoon(m, q + V(.19 * np.sign(q[0] - K[0]), .33, -.10), q + V(.02, .13, .02))
        if sw > .1:
            for i in range(5):
                u = (t * 1.7 + i * .2) % 1
                Z.dust(m, K + V(-2 + i, 4.4 - 3 * u, -1.0 + .4 * (i % 3)), u, .30, 10, i)
    elif s in ("s_grow", "s_grow2"):
        draw(m, t, *town1)
        Z.dust(m, HOME + V(0, 1.5, 3.4), (t - g_hun) / 1.3, 5.0, 90); Z.dust(m, HOME + V(0, 3.0, 2.6), (t - g_hun - .4) / 1.2, 4.0, 70, 4)
    elif where == "stairs":
        draw(m, t, ryu3)
    elif where == "attic":
        Z.basket(m, AT + V(0, 0, 0) if s != "s_signed" else AT + V(0, 0, -1.6))
        if s in ("s_room", "s_basket"):
            if s == "s_room":
                draw(m, t, ryu4)
            R = roll(.10) @ tilt(-.95)
            Z.paper(m, AT + V(.06, .56, .16), R, .60, .40); Z.seal(m, AT + V(.06, .56, .16) + R @ V(.20, -.12, .01), R, .8)
        if s in ("s_note", "s_seal"):
            R = roll(-.04 + .02 * sin(t * 1.7)) @ tilt(-.10 + .02 * sin(t * 2.3))
            c = AT + V(0, 1.7, 1.2)
            Z.paper(m, c, R, 1.10, .80); Z.seal(m, c + R @ V(.34, -.24, .012), R, 1.6)
            for d in (-1, 1):
                h = c + R @ V(.58 * d, -.10, .03)
                P.slab(m, h + V(.20 * d, -.55, .02), h + V(0, .04, 0), V(0, 0, 1), .16, .15, P.C("#26242f", P.CLOTH)); P.slab(m, h + V(.03 * d, -.10, .0), h + V(-.03 * d, .12, .0), V(0, 0, 1), .15, .145, P.C("#f6cfae", P.SKIN))
        if s == "s_signed":
            c = ryu5.head(t) + V(0, -.42, .52)
            if t < tsg + .5:
                Z.paper(m, c, tilt(-1.0) @ rot(pi), .58, .42)
            else:                                                             # crushed in the fist
                q = (ryu5.hand(0, t, ryu5.state(t)) + ryu5.hand(1, t, ryu5.state(t))) / 2 + V(0, .10, .02)
                for i in range(7):
                    m.box(q + .045 * V(sin(i * 2.4), cos(i * 1.7), sin(i * 3.1)), V(.17, .13, .15), P.C("#fdf3dc" if i % 2 else "#efe0bd"), 0, roll(i * 1.1) @ tilt(i * .8))
            draw(m, t, ryu5)
    elif where == "hall":
        Z.lectern(m, V(0, .925, 40.86), pi)
        for d in (-1, 1) if s not in ("s_turn", "s_wait") else ():
            Z.tvcam(m, V(2.15 * d, 0, 37.3), -.42 * d if t < tsh else -.30 * d, t)
        draw(m, t, mayor1, *[a for a in crowd if not too_near(s, a)])
        if s not in ("s_tv", "s_turn", "s_wait", "s_fall"):
            draw(m, t, ryu7 if t > tsy - .26 else ryu6)
        if ttu - 1 < t < tcr and s != "s_wait":
            draw(m, t, dad3)
        if tmc + .15 < t < tra - .05:
            S = ryu7.state(t)
            h = ryu7.hand(1, t, S)
            up_ = ryu7.head(t) + ryu7.frames(S)[1] @ V(0, -.10, .62) - h
            up_ /= np.linalg.norm(up_)
            h = h - ryu7.frames(S)[1] @ V(0, 0, .03)
            m.rod(h + up_ * .02, h + up_ * .24, .040, P.C("#2a2530", P.METAL), 0, 13); m.ball(h + up_ * .235, .052, P.C("#d9d4e0", P.METAL), n=13, m=9); m.ball(h + up_ * .30, .085, P.C("#8f94a6", P.KNIT), n=15, m=11)
        if s in ("s_crack", "s_fall", "s_mshock"):
            Z.crackline(m, t, ease(tcr + .55, tcr + 1.5, t))
            for i in range(5):
                Z.dust(m, HALL + V(-3 + 1.5 * i, 7 + (i * 7) % 5, -4.5), (t - t_fall - .5 - .22 * i) / 1.5, 3.6, 90, i)
            Z.dust(m, HALL + V(0, 1.0, -5.5), (t - t_fall - 1.0) / 2.0, 6.0, 110, 9)
            Z.debris(m, HALL + V(0, 0, -4.5), t - t_fall - .5)
    elif s in ("s_porch", "s_know", "s_down"):
        draw(m, t, dad4, ryu8)
        Z.dust(m, HOME + V(0, 2.9, 2.7), (t - g_down - .88) / 1.0, 3.6, 80)
    elif s == "s_plus":
        Z.dust(m, HOME + V(0, 5.2, 2.6), (t - g_one) / .7, 3.0, 70)
    elif where == "edit":
        i = next((j for j, q in enumerate(EDIT) if q[0] == s), 0)
        if s in ("e_walk", "e_walk2"):
            HH = dadW.draw(m, t)
        elif s == "e_ryu":
            draw(m, t, ryuE)
        elif s == "e_crowd":
            draw(m, t, *crowdE)
        else:
            HH = dadE.draw(m, t)
        if s not in ("e_ryu", "e_crowd"):                                       # eyes catch fire
            H_ = HH[1]
            g = sat((t - B(0)) / BEAT * .5 + .02) if s == "e_face" else 1.0
            for d in (-1, 1):
                q = HH[0] + H_ @ (V(.128 * d, .000, .372) * 1.03)
                m.ball(q, V(.050, .070, .022) * g * (1 + .10 * sin(t * 31)), P.C("#ff2a1a", P.GLOW), 0, H_, 15, 11)
                m.ball(q + H_ @ V(0, 0, .012), V(.024, .036, .016) * g, P.C("#fff0c0", P.GLOW), 0, H_, 11, 8)
        for k in range(20):
            Z.dust(m, HOME + V(0, 5.4 + 2.7 * k, 2.6), (t - B(k)) / .8, 3.4, 30, k)
        if s not in ("e_ryu", "e_crowd"):                                      # the aura: rising sparks, rings on the ground at every kick
            u = (np.arange(60) / 60 + t * .75) % 1
            r = np.random.default_rng(3).uniform(0, 1, (3, 60))
            c = (dadW if s in ("e_walk", "e_walk2") else dadE).state(t)["p"]
            w = .75 + .55 * r[0]
            a = r[1] * 2 * pi + t * 1.6
            beat_ = np.exp(-(((t - B(0)) / BEAT) % 1) * 3)
            on = ease(B(1), B(2), t) if s == "e_face" else 1.0
            for i in range(26):                                                # a blazing outline behind him
                x = -1 + 2 * (i + .5) / 26
                lick = .5 + .5 * sin(t * 13 + i * 2.3) * sin(t * 7.1 + i * 1.1)
                big = (1 - .45 * abs(x)) * (.75 + .45 * lick + .35 * beat_) * on
                for q, z, k in ((1.0, -.62, "#d81420"), (.72, -.52, "#ff5a1c"), (.42, -.44, "#ffc24a")):
                    P.lock(m, V(c[0] + x * 1.02 * (.55 + .45 * q), c[1] + (.2 + 1.3 * (1 - x * x)) * q, c[2] + z), V(.42 * x + .12 * sin(t * 9 + i), 1, 0), 2.1 * big * q + .02, .26 * q * on + .004, P.C(k, P.GLOW), .35)
            for i in range(60):
                z = (.012 + .030 * r[2][i]) * (1 - u[i] ** 2)
                m.ball(V(c[0] + w[i] * np.cos(a[i]), c[1] + u[i] * 3.8, c[2] + w[i] * np.sin(a[i]) * .7 - .15), (z, z * (1.6 + 2.5 * r[0][i]), z), P.C(("#ff4a1c", "#ffb040", "#ff2a3a")[i % 3], P.GLOW), n=7, m=5)
            for k in range(3):
                v = ((t - B(0)) / BEAT + k * .0) % 1 + k
                if v < 2.2 and (t - B(0)) / BEAT >= k:
                    q = .5 + 2.6 * (1 - (1 - v / 2.2) ** 2)
                    m.shape(V(c[0], c[1] + .02 + .004 * k, c[2]), [q, q + .10 * (1 - v / 2.2) + .004, q + .10 * (1 - v / 2.2) + .004], [0, .012, 0], P.C("#ff3a22", P.GLOW), 0, np.eye(3), 49)


# ================= camera =================
PLACE, EYES = {}, {}


def shot(name, place, t, keys, light="day", c=(0, 0, -4), size=20, sd=.12, hand=1.0, rim=1.0):
    """keys: (time, eye, aim, fov[, bank]); a hand-held drift is added on top."""
    keys = [(k[0], np.array(k[1], float), np.array(k[2], float), *k[3:]) for k in keys]
    a, b = keys[0][0], keys[-1][0]
    ks = []
    n = max(3, int((b - a) / .16))
    for i in range(-1, n + 2):
        q = a + (b - a) * i / n
        j = max(0, min(len(keys) - 2, next((u for u in range(len(keys) - 1) if q < keys[u + 1][0]), len(keys) - 2)))
        k0, k1 = keys[j], keys[j + 1]
        u = sat((q - k0[0]) / max(k1[0] - k0[0], 1e-6))
        e = u * u * (3 - 2 * u) if len(keys) > 2 else u + .12 * sin(pi * 2 * u) / (2 * pi) * -1
        d = np.linalg.norm(k0[2] - k0[1]) * .0040 * hand
        w = V(sin(q * 1.9 + a), .7 * sin(q * 2.7 + a * 2), sin(q * 1.3)) * d
        bk = [lerp(k0[4] if len(k0) > 4 else 0, k1[4] if len(k1) > 4 else 0, e) + .25 * hand * sin(q * 1.6 + a)]
        ks.append((q, tuple(lerp(k0[1], k1[1], e) + w), tuple(lerp(k0[2], k1[2], e) + w * .5), lerp(k0[3], k1[3], e), *bk))
    SHOTS.append(Shot(name, t, ks, light=light, shadow=(tuple(np.asarray(c, float)), size), sd=sd, rim=rim))
    PLACE[name] = place
    EYES[name] = [k[1] for k in ks]


def close(actor, t, o, aim=(0, 0, 0)):
    h = actor.head(t)
    return h + V(*o) * 1.32, h + V(*aim)


L_ = V(-8.6, 0, -8.2)
gr = W("rule", "grows")
shot("s_rule", "street", 0, [(0, (-5.0, 1.35, 1.3), (-7.4, 3.2, -6.0), 60), (gr - .1, (-5.3, 1.25, .9), (-7.4, 3.5, -6), 58), (gr + .35, (-5.0, 1.05, 1.7), (-7.8, 5.4, -7), 66), (3.3, (-4.9, 1.0, 1.9), (-7.8, 5.6, -7), 66)], c=(-7, 0, -5), size=17)
sm = W("small", "small") - .10
shot("s_small", "street", sm, [(sm, (-6.2, 1.75, .9), (-7.3, 3.6, -5.0), 62), (4.75, (-6.4, 1.7, .5), (-7.4, 4.1, -5.0), 62)], c=(-7, 0, -5), size=17)
bg = a_("big") - .06
shot("s_big", "street", bg, [(bg, (-3.4, .9, 6.5), (-7.8, 6.5, -8), 66), (g_big, (-3.3, .8, 6.8), (-7.9, 8, -8), 66), (g_big + 1.0, (-2.9, .7, 7.6), (-8.2, 26, -8), 76), (6.55, (-2.9, .7, 7.8), (-8.2, 27, -8), 77)], c=(-7, 0, -4), size=26)
hd = a_("hide") - .06
top = FH_ = 2.7 * 40
shot("s_hide", "street", hd, [(hd, L_ + V(5.5, top + 9.5, 7.5), L_ + V(1.6, top - 9, .6), 66, 4), (8.5, L_ + V(3.4, top + 7.4, 6.4), L_ + V(1.0, top - 5, .6), 60, -3)], c=L_ + V(0, top - 2, 0), size=14)
my = a_("mayor") - .14
shot("s_mayor", "hall", my, [(my, (.9, 1.5, 36.3), (0, 2.2, 41.4), 44), (9.05, (.7, 1.3, 36.0), (0, 2.6, 41.4), 48), (9.75, (.6, .9, 29.0), (0, 24, 46), 78), (10.5, (.6, .9, 28.6), (0, 26, 46), 79)], light="plaza", c=(0, 0, 40), size=26)
on = a_("one") - .08
shot("s_one", "street", on, [(on, (.45, 1.55, 4.6), (-.33, 2.05, -6), 52), (z_("never") + .02, (.05, 1.6, 2.5), (-.40, 1.85, -6), 48)], c=(0, 0, -5), size=15)
la = a_("laughs") - .05
shot("s_laughs", "street", la, [(la, (-.4, 1.9, -5.2), (.2, 1.45, 2.5), 60), (15.0, (-.2, 1.75, -4.7), (.2, 1.5, 2.5), 58)], light="plaza", c=(0, 0, 0), size=13)
# kitchen
bi = a_("birthday") - .10
IN = dict(light="room", c=K + V(0, 0, 90), size=9)
shot("s_bday", "kitchen", bi, [(bi, K + V(.5, 2.9, 8.0), K + V(0, 1.75, 0), 46), (16.6, K + V(.1, 2.45, 6.7), K + V(0, 1.65, 0), 46), (tq - .1, K + V(0, 2.4, 6.3), K + V(0, 1.65, 0), 46)], **IN)
e, f = close(ryu2, 18.6, (1.55, .12, 2.5), (.05, -.16, 0)); e2, _ = close(ryu2, 18.6, (1.25, .05, 1.95))
shot("s_why", "kitchen", tq - .10, [(tq - .1, e, f, 38), (ty - .12, e2, f + V(0, .03, 0), 36)], **IN)
e, f = close(dad2, 20.4, (-1.45, .05, 2.5), (-.03, -.14, 0)); e2, _ = close(dad2, 20.4, (-1.10, .0, 1.75))
shot("s_mother", "kitchen", ty - .12, [(ty - .12, e, f, 38), (tm + .5, lerp(e, e2, .6), f, 37), (ts - .06, e2, f, 35)], **IN)
shot("s_shake", "kitchen", ts - .06, [(ts - .06, K + V(-.5, 2.0, 7.2), K + V(0, 1.8, 0), 49, -3), (th - .05, K + V(.4, 2.1, 6.9), K + V(0, 1.85, 0), 49, 4)], hand=6, sd=.05, **IN)
shot("s_grow", "street", th - .05, [(th - .05, (1.4, 1.2, 6.8), (-.1, 3.0, -7), 58), (g_hun + .25, (1.5, 1.0, 7.4), (-.1, 6.0, -8), 64), (g_hun + 1.35, (1.9, .7, 9.2), (-.1, 31, -9), 82), (tl - .1, (2.0, .7, 9.4), (-.1, 33, -9), 83)], c=(0, 0, -3), size=20, hand=2.4)
e, f = close(ryu2, 26.4, (1.35, .15, 2.25), (.05, -.12, 0)); e2, _ = close(ryu2, 26.4, (1.05, .05, 1.65))
shot("s_lied", "kitchen", tl - .10, [(tl - .1, e, f, 37), (te - .08, e2, f, 36)], **IN)
shot("s_ever", "kitchen", te - .08, [(te - .08, *close(dad2, 27.8, (-2.6, .20, 2.7), (-.25, -.25, 0)), 38), (tr - .08, *close(dad2, 27.8, (-2.2, .10, 2.3), (-.2, -.25, 0)), 37)], **IN)
# up the stairs
q0, q1 = ryu3.base(tr - .05)[0], ryu3.base(to - .1)[0]
shot("s_ran", "stairs", tr - .08, [(tr - .08, q0 + V(4.4, 2.5, 4.6), q0 + V(.5, 1.6, 0), 48), (to - .10, q1 + V(4.0, 2.2, 4.4), q1 + V(.5, 1.6, 0), 48)], light="room", c=ST + V(0, 0, 90), size=11, hand=3)
IA = dict(light="room", c=AT + V(0, 0, 90), size=8)
shot("s_room", "attic", to - .10, [(to - .1, AT + V(1.3, 2.9, 6.9), AT + V(0, 1.55, -.6), 52), (tb - .05, AT + V(.9, 2.5, 5.7), AT + V(0, 1.25, -.4), 48)], **IA)
shot("s_basket", "attic", tb - .05, [(tb - .05, AT + V(1.25, 1.9, 2.5), AT + V(0, .42, 0), 42), (tn + .1, AT + V(.7, 1.55, 1.9), AT + V(.02, .46, .02), 38), (tg - .06, AT + V(.35, 1.45, 1.35), AT + V(.05, .54, .12), 36)], **IA)
shot("s_note", "attic", tg - .06, [(tg - .06, AT + V(.14, 1.85, 4.55), AT + V(0, 1.60, 1.2), 44), (tsg - .06, AT + V(.04, 1.78, 4.0), AT + V(0, 1.66, 1.2), 43)], **IA)
shot("s_seal", "attic", tsg - .06, [(tsg - .06, AT + V(.40, 1.60, 2.75), AT + V(.20, 1.54, 1.2), 35), (tsg + .42, AT + V(.40, 1.56, 2.35), AT + V(.28, 1.50, 1.2), 33)], **IA)
shot("s_signed", "attic", tsg + .42, [(tsg + .42, *close(ryu5, tsg + .8, (.5, -.15, 2.7), (0, -.22, 0)), 38), (twk - .06, *close(ryu5, tsg + .8, (.25, -.12, 2.0), (0, -.12, 0)), 37)], **IA)
# the broadcast
PL = dict(light="plaza", c=(0, 0, 37), size=20)
kw = []
for u in np.linspace(0, 1, 7):
    q = lerp(twk - .06, tar - .08, u)
    zz = ryu6.base(q)[0][2]
    kw.append((q, (.80 - .3 * u, 1.35, min(zz + 4.2 - .8 * u, 40.0)), (0, 1.50, zz), 47))
shot("s_walk", "hall", twk - .06, kw, light="day", c=(0, 0, 34), size=14, hand=2.5)
shot("s_are", "hall", tar - .08, [(tar - .08, (1.08, 1.80, 32.9), (-.12, 2.0, 40.4), 42), (tby - .10, (1.02, 1.80, 33.4), (-.12, 2.05, 40.4), 41)], **PL)
e, f = close(mayor1, 38.5, (.75, -.25, -3.3), (0, -.22, 0)); e2, _ = close(mayor1, 38.5, (.35, -.15, -2.45))
shot("s_boy", "hall", tby - .10, [(tby - .1, e, f, 40), (tsh - .08, e2, f + V(0, .05, 0), 38)], **PL)
shot("s_tower", "hall", tsh - .08, [(tsh - .08, (1.0, 1.45, 33.4), (0, 3.4, 42), 50), (g_tow - .05, (1.0, 1.3, 33.2), (0, 5, 43), 55), (g_tow + 1.0, (.8, .9, 30.0), (0, 27, 46), 80), (a_("tv") - .03, (.8, .9, 29.7), (0, 28, 46), 81)], hand=2, **PL)
shot("s_tv", "hall", a_("tv") - .03, [(a_("tv") - .03, (-3.1, 2.0, 40.8), (.1, 1.40, 34.0), 54), (tsy - .24, (-2.7, 1.9, 40.5), (.1, 1.40, 34.0), 51)], light="day", c=(0, 0, 35), size=12)
mid = lambda t: (ryu7.head(t) + mayor1.head(t)) / 2
q = mid(tsy + .8)
shot("s_say", "hall", tsy - .24, [(tsy - .24, q + V(.75, -.05, -5.0), q + V(0, -.25, 0), 42), (tgv - .06, q + V(.55, -.02, -4.4), q + V(0, -.20, 0), 40)], **PL)
e, f = close(mayor1, tgv + .9, (1.05, .05, -3.3), (.12, -.20, 0)); e2, _ = close(mayor1, tgv + .9, (.85, .02, -2.7))
shot("s_give", "hall", tgv - .06, [(tgv - .06, e, f, 38), (tmc - .08, e2, f, 36)], **PL)
e, f = close(ryu7, tmc + .8, (-.55, .0, -3.0), (0, -.26, 0)); e2, _ = close(ryu7, tmc + .8, (-.35, -.05, -2.2))
shot("s_mic", "hall", tmc - .08, [(tmc - .08, e, f, 40), (tnm - .06, e2, f + V(0, .08, 0), 38)], **PL)
e, f = close(ryu7, tnm + .8, (-.18, -.10, -2.1), (0, -.10, 0)); e2, _ = close(ryu7, tnm + .8, (-.10, -.08, -1.65))
shot("s_notmy", "hall", tnm - .06, [(tnm - .06, e, f, 36), (ttu - .08, e2, f, 35)], hand=.6, **PL)
shot("s_turn", "hall", ttu - .08, [(ttu - .08, (.6, 2.5, 37.8), (0, 1.4, 31.8), 54), (twa - .02, (.5, 2.9, 38.0), (0, 1.9, 30.5), 54)], light="day", c=(0, 0, 33), size=13)
shot("s_wait", "hall", twa - .02, [(twa - .02, (.5, 2.6, 33.2), (0, 21, -9), 60), (tdi - .06, (.4, 2.6, 31.0), (0, 22, -9), 58)], light="day", c=(0, 0, 25), size=20, hand=.6)
shot("s_didnt", "street", tdi - .06, [(tdi - .06, (4.4, 1.4, 6.8), (-.2, 14, -9), 70), (tin - .04, (4.1, 1.4, 6.2), (-.2, 14, -9), 69)], c=(0, 0, -5), size=16, hand=.3)
shot("s_inch", "street", tin - .04, [(tin - .04, (.8, 1.9, 1.6), (0, 2.0, -6.5), 46), (ttr - .08, (.7, 1.9, 1.0), (0, 2.0, -6.5), 45)], c=(0, 0, -5), size=12, hand=.2)
e, f = close(ryu7, ttr + .5, (-.75, .05, -2.9), (0, -.15, 0)); e2, _ = close(ryu7, ttr + .5, (-.45, .0, -2.3))
shot("s_truth", "hall", ttr - .08, [(ttr - .08, e, f, 38), (tra - .08, e2, f, 36)], **PL)
e, f = close(dad3, tra + .8, (.75, .05, 3.0), (0, -.18, 0)); e2, _ = close(dad3, tra + .8, (.35, .0, 2.1))
shot("s_raised", "hall", tra - .08, [(tra - .08, e, f, 40), (tcr - .10, e2, f + V(0, .06, 0), 36)], light="day", c=(-.5, 0, 27), size=9)
e, f = close(mayor1, tcr + .5, (.9, -.15, -2.9), (0, -.22, 0))
shot("s_mshock", "hall", tcr - .10, [(tcr - .1, e, f, 40), (tcr + .85, e + V(-.4, -.1, .5), f + V(0, .05, 0), 42)], hand=2, **PL)
shot("s_fall", "hall", tcr + .85, [(tcr + .85, (.8, 2.6, 24.0), (0, 24, 46), 76), (t_fall + 1.2, (.6, 2.8, 22.0), (0, 23, 48), 77), (tso - .12, (.4, 3.0, 20.5), (0, 13, 47), 74)], hand=4, light="plaza", c=(0, 0, 36), size=26)
# home
EV = dict(light="evening", c=(0, 0, -5), size=11)
q = (dad4.head(tso + 1) + ryu8.head(tso + 1)) / 2
shot("s_porch", "street", tso - .12, [(tso - .12, q + V(.9, .40, 6.2), q + V(0, -.25, 0), 41), (tkn - .10, q + V(.5, .25, 5.0), q + V(0, -.20, 0), 40)], **EV)
shot("s_down", "street", tkn - .10, [(tkn - .1, q + V(.2, .2, 4.7), q + V(0, -.12, 0), 39), (g_down + .04, q + V(.3, .1, 5.0), q + V(0, .0, 0), 41), (g_down + .32, V(2.2, 1.2, 5.4), V(0, 7.5, -8), 72), (g_down + .85, V(2.0, 1.3, 4.6), V(0, 3.0, -8), 62), (tsoo - .12, V(1.6, 1.5, 3.4), V(0, 2.1, -7), 52)], hand=2, **EV)
IV = dict(light="room", c=K + V(0, 0, 90), size=9)
shot("s_soup", "kitchen", tsoo - .12, [(tsoo - .12, K + V(-.2, 2.4, 6.4), K + V(0, 1.65, 0), 46), (tsp, *close(dad5, tsp, (-1.9, .15, 3.0), (-.12, -.2, 0)), 42), (tde - .10, *close(dad5, tsp, (-1.7, .1, 2.6), (-.1, -.2, 0)), 40)], **IV)
e, f = close(ryu9, tde + .4, (1.35, .05, 2.4), (.03, -.10, 0)); e2, _ = close(ryu9, tde + .4, (1.15, .02, 1.95))
shot("s_deli", "kitchen", tde - .10, [(tde - .1, e, f, 38), (g_one - .05, e2, f, 36)], **IV)
shot("s_plus", "street", g_one - .05, [(g_one - .05, (3.0, 1.4, 4.6), (0, 3.6, -8), 58), (g_one + .10, (3.1, 1.3, 5.0), (0, 4.4, -8), 62), (tbi - .28, (3.1, 1.3, 5.1), (0, 4.5, -8), 62)], hand=3, **EV)
e, f = close(dad5, tbi + .8, (-1.35, .0, 2.6), (0, -.10, 0)); e2, f2 = close(dad5, DROP - .1, (-.62, -.05, 1.55), (0, -.04, 0))
shot("s_bitch", "kitchen", tbi - .28, [(tbi - .28, e, f, 40), (tbi + .5, lerp(e, e2, .2), f, 39), (DROP - .02, e2, f2, 34)], hand=.7, **IV)
# the edit: a cut every two beats
NI = dict(light="edit", c=(0, 0, -3), size=12, rim=1.25)
hE = dadE.head(B(1))
EDIT = [("e_face", 0, [(0, hE + V(.05, -.10, 2.6), hE + V(0, -.05, 0), 34), (2, hE + V(.0, -.06, 1.7), hE, 32)]),
        ("e_walk", 2, [(2, V(.5, .45, 3.6), V(0, 2.3, -4), 58, 6), (4, V(.2, .40, 3.0), V(0, 2.4, -4), 56, -4)]),
        ("e_side", 4, [(4, hE + V(2.0, -.2, 2.5), hE + V(0, .02, 0), 42), (6, hE + V(1.2, .0, 2.4), hE + V(0, .06, 0), 39)]),
        ("e_ryu", 6, [(6, ryuE.head(B(7)) + V(-.7, .1, -2.5), ryuE.head(B(7)) + V(0, -.12, 0), 38), (8, ryuE.head(B(7)) + V(-.4, .0, -1.7), ryuE.head(B(7)), 34)]),
        ("e_spin", 8, [(8, hE + V(-2.6, -.5, 2.4), hE + V(0, -.08, 0), 47, -8), (10, hE + V(2.6, -.6, 2.6), hE + V(0, -.08, 0), 47, 8)]),
        ("e_walk2", 10, [(10, V(-.6, .5, 5.6), V(0, 3.0, -2), 56, -6), (12, V(-.2, .5, 6.2), V(0, 3.0, -2), 54, 4)]),
        ("e_crowd", 12, [(12, V(-.4, 1.9, -.6), V(.1, 1.45, 6.4), 46, 5), (14, V(.2, 1.7, .3), V(.1, 1.5, 6.4), 46, -4)]),
        ("e_hero", 14, [(14, V(1.4, .25, 2.0), V(0, 5.0, -6), 74, 5), (16, V(1.0, .2, 1.4), V(0, 5.6, -6), 78, -3)]),
        ("e_stare", 16, [(16, hE + V(.0, -.04, 3.1), hE + V(0, -.05, 0), 36), (20.6, hE + V(0, .0, 1.75), hE + V(0, .0, 0), 33)])]
for name, b0, ks in EDIT:
    shot(name, "edit", B(b0) if b0 else DROP, [(B(k[0]), *k[1:]) for k in ks], hand=1.5, **dict(NI, light="plaza" if name in ("e_ryu", "e_crowd") else "edit", c=(0, 0, 6) if name == "e_crowd" else (0, 0, -3)))

scene = Scene(length=round(END * 30) / 30, fps=FPS, shots=SHOTS, world=Z.world, animate=animate, cues=(), music=0, signs=("", "GET RID OF HIM", "LIVE"), shader=P.SHADER)
