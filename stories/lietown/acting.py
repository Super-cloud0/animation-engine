"""Actors for the block people: keyed poses, planted feet, breathing, blinking, speech."""
import json
from math import atan2, cos, pi, sin
from pathlib import Path

import numpy as np

import people as P
from engine.animation import steps
from engine.core import V, ease, lerp, roll, rot, sat, tilt, unit

HERE = Path(__file__).resolve().parent
WORDS = json.loads((HERE / "words.json").read_text())
SPOKEN = {}
for w in WORDS:
    SPOKEN.setdefault(w["spk"], []).append((w["s"], max(w["e"], w["s"] + .08)))


def kf(keys, t, dur=0.35, over=0.0):
    """Each (time, value[, seconds]) is reached with an ease and an optional overshoot that settles."""
    val = keys[0][1]
    for k in keys[1:]:
        if t < k[0]:
            break
        d = k[2] if len(k) > 2 else dur
        x = sat((t - k[0]) / d)
        e = x * x * (3 - 2 * x)
        y = max(0.0, t - k[0] - d * .75)
        e += over * sin(min(y * 11 / max(d / .35, .5), 3 * pi)) * np.exp(-y * 6)
        val = val + (k[1] - val) * e
    return val


def hold(keys, t):
    v = keys[0][1]
    for a, b in keys:
        if t >= a:
            v = b
    return v


# hand targets: outward, up, forward from the hip, in body units
HAND = dict(chest=(.12, .55, .50), hips=(.60, .16, .10), up=(.66, 1.50, .12), wave=(.74, 1.40, .22), open=(.98, .55, .42), offer=(.42, .55, .84),
            point=(.42, .86, .98), table=(.36, .66, .52), head=(.50, 1.42, .16), chin=(.16, 1.02, .46), belly=(.22, .28, .44), miclow=(.30, .46, .54), cross=(-.12, .46, .40), cross2=(-.06, .52, .47),
            lectern=(.44, .34, .66), fist=(.62, 1.62, .18), throat=(.10, .86, .42), mic=(.20, .76, .60), spoon=(.16, .98, .56), bowl=(.40, .66, .52), cheer=(.72, 1.55, .05),
            phone=(.20, .78, .56), back=(.42, .06, -.30), wide=(1.10, .82, .10), camera=(.26, 1.16, .58), reach=(.20, .72, 1.02), basket=(.24, .10, .74), face=(.18, 1.36, .52))


class Actor:
    """tracks: pos, move[(t0,t1,to)], yaw, turn, nod, lean, bank, bob, sit, face, L, R, jump[(t0,t1,h)], shake, voice"""

    def __init__(self, look, seed=0.0, voice=None, **k):
        self.L, self.k, self.seed, self.voice = look, k, seed, SPOKEN.get(voice, ())

    def ground(self, x, z):
        g = self.k.get("floor")
        return g(x, z) if g else None

    def base(self, t):
        p = np.array(self.k["pos"], float)
        gait = None
        for a, b, q, *run in self.k.get("move", ()):
            if t < a:
                break
            q = np.array(q, float)
            u = sat((t - a) / (b - a))
            r = 0.12
            s = (u * u / (2 * r) if u < r else u - r / 2 if u < 1 - r else 1 - r - (1 - u) ** 2 / (2 * r)) / (1 - r)
            d = np.linalg.norm((q - p)[[0, 2]])
            if t < b and d > .5:
                L = 0.62 if not run else 0.88
                n = max(2, round(d / L))
                gait = (p.copy(), (q - p) / d, d * s, d / n, min(ease(a, a + .18, t), 1 - ease(b - .2, b, t)), bool(run))
            p = p + (q - p) * s
        if self.k.get("floor"):                                           # the body glides over steps, only the feet land on them
            d = gait[1] if gait else V(0, 0, 0)
            p[1] = np.mean([self.ground(p[0] + d[0] * q, p[2] + d[2] * q) for q in np.linspace(-.30, .30, 13)])
        return p, gait

    def speech(self, t):
        """(is a word sounding, accent of the current word)"""
        on, acc = False, 0.0
        for a, b in self.voice:
            if a - .02 <= t < b + .03:
                on = True
            if a <= t < a + .6 and b - a > .16:
                acc = max(acc, min(1, (b - a) * 2.6) * sin(min(pi, (t - a) * 9)) if t - a < pi / 9 else 0)
        return on, acc

    def state(self, t):
        k, s0 = self.k, self.seed
        p, gait = self.base(t)
        g = lambda n, d=0.0, **a: kf(k[n], t, **a) if n in k else d
        talk, acc = self.speech(t)
        sit = g("sit")
        shake = g("shake", dur=.12)
        S = dict(p=p, gait=gait, sit=sit, talk=talk, yaw=g("yaw", dur=.45),
                 turn=g("turn", over=.10) + .035 * sin(t * .9 + s0) + .02 * sin(t * 2.1 + s0 * 2),
                 nod=g("nod", over=.12) + .018 * sin(t * 1.3 + s0) + .085 * acc,
                 lean=g("lean", over=.08) + .012 * sin(t * 1.1 + s0) + .03 * acc,
                 bank=g("bank", over=.10) + .014 * sin(t * .8 + s0) + .02 * acc * sin(t * 2 + s0),
                 bob=g("bob") - .40 * sit + .006 * sin(t * 2.3 + s0))
        if shake:
            S["turn"] += .10 * shake * sin(t * 41 + s0); S["bob"] += .03 * shake * sin(t * 53 + s0 * 3); S["bank"] += .05 * shake * sin(t * 37 + s0)
        lol = g("laugh", dur=.2)
        if lol:
            S["bob"] += .055 * lol * abs(sin(t * 11 + s0)); S["lean"] += lol * (.10 + .07 * sin(t * 11 + s0)); S["nod"] += lol * .10 * sin(t * 11 + s0 + 1)
        for a, b, h in k.get("jump", ()):
            if a <= t < b:
                u = (t - a) / (b - a)
                S["bob"] += h * sin(pi * u); S["air"] = h * sin(pi * u)
            if b <= t < b + .22:
                S["bob"] -= .13 * sin(pi * (t - b) / .22)
        return S

    def frames(self, S):
        g = self.L.get("size", 1)
        A = rot(S["yaw"])
        B = A @ roll(S["bank"]) @ tilt(S["lean"])
        return A, B, S["p"] + V(0, (P.HIP + S["bob"]) * g, 0), g

    def head(self, t):
        A, B, hip, g = self.frames(self.state(t))
        return hip + B @ V(0, 1.385 * g, 0)

    def hand(self, i, t, S):
        A, B, hip, g = self.frames(S)
        d = (-1, 1)[i]
        L = self.L
        w = (.36 if L.get("lady") else .40) * L.get("wide", 1) * (1 + .10 * L.get("fat", 0)) + (.155 if L.get("lady") else .175) + .038
        s0 = self.seed

        def world(v):
            if callable(v):
                return np.asarray(v(t), float)
            if isinstance(v, str):
                if v == "rest":
                    q = V(w, -.06, .05 + .012 * sin(t * 1.9 + s0 + d))
                    if S["sit"] > .5:
                        q = V(w - .10, .10, .42)
                    if S["gait"]:
                        o, dr, dist, st, ww, run = S["gait"]
                        c = cos(dist / st * pi) * d
                        q = lerp(q, V(w, (.24 if run else 0) + .10 * c * c, .06 + (.62 if run else .40) * c), ww)
                    return hip + B @ (q * V(d, 1, 1) * g)
                q = V(*HAND[v])
                j = V(.012 * sin(t * 2.3 + s0 + i), .014 * sin(t * 1.7 + s0 + i * 2), 0)
                if v == "wave":
                    j = V(.17 * sin(t * 12), .02 * sin(t * 24), 0)
                if v in ("up", "cheer", "fist"):
                    j = j + V(0, .05 * sin(t * 9 + s0 + i), 0)
                return hip + B @ ((q * V(d, 1, 1) + j) * g)
            return np.asarray(v, float)

        ks = self.k.get("LR"[i], [(0, "rest")])
        val = world(ks[0][1])
        for q in ks[1:]:
            if t < q[0]:
                break
            dur = q[2] if len(q) > 2 else .34
            x = sat((t - q[0]) / dur)
            e = x * x * (3 - 2 * x)
            y = max(0.0, t - q[0] - dur * .8)
            e += .10 * sin(min(y * 12, 2 * pi)) * np.exp(-y * 7)
            tgt = world(q[1])
            mid = 0 if isinstance(q[1], str) and q[1] == "table" else B @ V(.10 * d, .03, .10) * g * sin(pi * x)             # hands travel in arcs
            val = val + (tgt - val) * e + mid * min(1, np.linalg.norm(tgt - val) * 1.6)
        return val

    def face(self, t, talk):
        e = hold(self.k.get("face", [(0, "smile")]), t)
        shut = any(a <= t < b for a, b in self.k.get("shut", ()))
        c = (t + self.seed * 1.37) % 3.4
        if e not in ("laugh", "blink", "squint", "surprised") and (shut or c < .11 or 1.9 < c < 2.0 and int(t + self.seed) % 3 == 0):
            e += "+shut"
        return e + ("+talk" if talk and e.split("+")[0] != "laugh" else "")

    def draw(self, m, t):
        S = self.state(t)
        A, B, hip, g = self.frames(S)
        p = S["p"]
        w = (.36 if self.L.get("lady") else .40) * self.L.get("wide", 1) * (1 + .10 * self.L.get("fat", 0)) * .5 + .004
        feet = [(p + A @ V(w * d * g, 0, S["sit"] * .52) + V(0, S.get("air", 0) * g, 0), A) for d in (-1, 1)]
        if S["gait"]:
            o, dr, dist, st, ww, run = S["gait"]
            D = rot(atan2(dr[0], dr[2]))
            ph = dist / st

            def at(j, d):
                q = o + dr * ((j + .5) * st) + D @ V(w * d * g, 0, 0)
                y = self.ground(q[0], q[2])
                if y is not None:
                    q[1] = y
                return q
            wf = steps(ph, at, contact=.72 if run else 1.0)
            feet = []
            for d, f in zip((-1, 1), wf):
                still = p + A @ V(w * d * g, 0, 0)
                q = lerp(still, f[0], ww)
                feet.append((q, D))
            S["bob"] += ww * ((.09 if run else .035) * sin(ph * pi) ** 2 - (.05 if run else .03)); S["bank"] += .035 * ww * cos(ph * pi); S["lean"] += ww * (.20 if run else .05); S["turn"] += .05 * ww * cos(ph * pi)
        hands = [self.hand(i, t, S) for i in (0, 1)]
        return P.figure(m, t, self.L, p, S["yaw"], turn=S["turn"], nod=S["nod"], lean=S["lean"], bank=S["bank"], bob=S["bob"], hands=hands, feet=feet, expression=self.face(t, S["talk"]))
