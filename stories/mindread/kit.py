"""Actors, props and the three sets for the mindread story."""
import json
from math import cos, pi, sin
from pathlib import Path

import numpy as np

from engine.animation import steps
from engine.characters import pose
from engine.characters.presets import CharacterSpec
from engine.core import V, align, ease, lerp, rot, roll, sat, tilt, up
from engine.environments import bank, house, lantern, pine, terrain

ryu = CharacterSpec("Ryu", "idol", "#f6cfae", "#141418", "#ffffff", hair="#f2f2f6", ratio=1.0, band=(0.96, 1.04))
lily = CharacterSpec("Lily", "idolf", "#ffd9c4", "#e9dcc4", "#2b2b30", hair="#f5cd5a", hat="#ff9fc0",
                     mouth="#e0507a", ratio=1.05, band=(1.01, 1.09))
fear = CharacterSpec("Fear", "idol", "#1d1638", "#120d26", "#1d1638", hair="#0f0a20", hat="#0f0a20",
                     cheek="#1d1638", eyes="#090614", mouth="#ff4d6d")
barista = CharacterSpec("Barista", "swept", "#e8b48c", "#3f7d6b", "#fff2dc", hair="#3a2418")
walker1 = CharacterSpec("Walker1", "knit", "#f0c7a0", "#b8405e", "#ffe9c9", hat="#f2b63c")
walker2 = CharacterSpec("Walker2", "swept", "#ffdcc2", "#3d6fa3", "#f4e3c4", hair="#5a2f1e")
guest1 = CharacterSpec("Guest1", "curl", "#ffe3cf", "#c9603f", "#ffe0a8", hair="#6b3a24")
guest2 = CharacterSpec("Guest2", "knit", "#d9a27a", "#4b5d9c", "#f3e7cf", hat="#d98a3d")

WORDS = json.loads((Path(__file__).parent / "words.json").read_text(encoding="utf-8"))
LILY_WORDS = [(w["s"], w["e"]) for w in WORDS if w["spk"] == "lily"]


# ---------------- keyframes ----------------
def kf(keys, t, dur=0.4, snap=0.0):
    """Hold keyframes: each (time, value[, dur]) eases in over dur seconds, with a little overshoot."""
    val = keys[0][1]
    for k in keys[1:]:
        if t < k[0]:
            break
        x = sat((t - k[0]) / (k[2] if len(k) > 2 else dur))
        e = x * x * (3 - 2 * x) + snap * sin(pi * x) * x * (1 - x) * 4
        val = val + (k[1] - val) * e
    return val


def step(keys, t):
    val = keys[0][1]
    for a, v in keys:
        if t >= a:
            val = v
    return val


# hand poses, relative to the hip: (outward, up, forward)
H = dict(
    rest=(0.5, 0.05, 0.1), lap=(0.2, 0.14, 0.5), table=(0.34, 0.46, 0.78), cup=(0.13, 0.6, 0.74),
    sip=(0.13, 1.16, 0.6), head=(0.5, 1.78, 0.12), face=(0.17, 1.5, 0.6), chest=(0.09, 0.62, 0.42),
    chin=(0.13, 1.03, 0.5), up=(0.62, 2.05, 0.15), open=(0.8, 0.95, 0.42), reach=(0.12, 0.92, 1.0),
    out=(0.95, 1.15, 0.1), throat=(0.05, 0.98, 0.44), hair=(0.46, 1.42, 0.2), wave=(0.7, 1.85, 0.3),
    clap=(0.07, 0.95, 0.6), offer=(0.12, 0.95, 0.95), sign=(0.34, 2.08, 0.3), back=(0.2, 0.2, -0.35),
    push=(0.3, 1.0, 0.9), hip=(0.42, 0.22, 0.12), belly=(0.12, 0.35, 0.42), claw=(0.95, 1.7, 0.75),
)
L_HIP = 1.36


class Actor:
    def __init__(self, spec, name, **tracks):
        self.spec, self.name, self.k = spec, name, tracks
        self.phase = {"ryu": 0.0, "lily": 1.7}.get(name, len(name) * 0.9)

    def base(self, t):
        """Position, gait phase (None when standing) and walking weight."""
        p = np.array(self.k["pos"][0][1], float)
        gait = None
        for a, b, q in self.k.get("move", ()):
            if t < a:
                break
            q = np.array(q, float)
            u = sat((t - a) / (b - a))
            r = 0.14
            s = (u * u / (2 * r) if u < r else u - r / 2 if u < 1 - r else 1 - r - (1 - u) ** 2 / (2 * r) + 0.0) / (1 - r)
            if u >= 1 - r:
                s = 1 - (1 - u) ** 2 / (2 * r) / (1 - r)
            d = np.linalg.norm(q - p)
            if t < b and d > 0.9:
                n = max(2, round(d / 0.62))
                gait = (p.copy(), (q - p) / d, d * s, d / n, min(ease(a, a + 0.25, t), 1 - ease(b - 0.25, b, t)))
            p = p + (q - p) * s
        return p, gait

    def state(self, t):
        k = self.k
        p, gait = self.base(t)
        if "dist" in k and k["dist"][0] <= t < k["dist"][1]:       # follow a moving line
            f = k["dist"][2]
            o = np.array(k["dist"][3], float)
            d = f(t)
            p = o + V(1, 0, 0) * d
            gait = (o, V(1, 0, 0), d, 0.62, min(ease(k["dist"][0], k["dist"][0] + 0.2, t), 1 - ease(k["dist"][1] - 0.3, k["dist"][1], t)))
        g = lambda n, d=0.0, **a: kf(k[n], t, **a) if n in k else d
        ph = self.phase
        sit = g("sit", 0.0, dur=0.55)
        yaw = g("yaw", 0.0, dur=0.5)
        s = dict(p=p, yaw=yaw, sit=sit, gait=gait,
                 turn=g("turn", snap=0.12) + 0.05 * sin(t * 0.83 + ph) + 0.03 * sin(t * 1.9 + ph * 2),
                 nod=g("nod", snap=0.12) + 0.025 * sin(t * 1.3 + ph),
                 lean=g("lean", snap=0.1) + 0.015 * sin(t * 1.05 + ph),
                 bank=g("bank", snap=0.1) + 0.02 * sin(t * 0.7 + ph),
                 bob=g("bob") - 0.5 * sit + 0.012 * sin(t * 2.2 + ph))
        shake = g("shake", 0.0, dur=0.2)
        s["turn"] += shake * sin(t * 17)
        s["bob"] += 0.05 * g("bounce", 0.0, dur=0.2) * abs(sin(t * 10))
        s["lean"] += 0.06 * g("bounce", 0.0, dur=0.2) * sin(t * 10)
        if self.name == "lily" and self.talking(t):
            s["nod"] += 0.05 * sin(t * 7.5)
            s["turn"] += 0.05 * sin(t * 3.1)
        return s

    def talking(self, t):
        return any(a <= t < b for a, b in (LILY_WORDS if self.name == "lily" else self.k.get("talk", ())))

    def frame(self, s):
        A = rot(s["yaw"])
        hip = s["p"] + V(0, L_HIP + s["bob"], 0)
        return A, A @ roll(s["bank"]) @ tilt(s["lean"]), hip

    def head(self, t):
        s = self.state(t)
        A, B, hip = self.frame(s)
        return hip + B @ V(0, 1.49, 0.082)

    def hand(self, i, t, s=None):
        s = s or self.state(t)
        A, B, hip = self.frame(s)
        d = (-1, 1)[i]
        sway = V(0, 0.018 * sin(t * 2.4 + i * 2 + self.phase), 0.012 * sin(t * 1.7 + i))

        def world(v):
            if callable(v):
                return np.asarray(v(t), float)
            if isinstance(v, str):
                if v == "rest" and s["gait"]:
                    q = s["gait"][4]
                    sw = cos(s["gait"][2] / s["gait"][3] * pi) * d
                    a = lerp(np.array(H["rest"]), np.array(H["lap"]), s["sit"])
                    w = lerp(a, V(0.5, 0.12 + 0.12 * sw * sw, 0.1 + 0.42 * sw), q)
                    return hip + B @ (w * V(d, 1, 1))
                x, y, z = lerp(np.array(H["rest"]), np.array(H["lap"]), s["sit"]) if v == "rest" else H[v]
                w = V(0, 0, 0)
                if v == "wave":
                    w = V(0.16 * sin(t * 13), 0, 0)
                return hip + B @ (V(x * d, y, z) + w)
            return np.asarray(v, float)

        keys = self.k.get("LR"[i], [(0, "rest")])
        val = world(keys[0][1])
        for key in keys[1:]:
            if t < key[0]:
                break
            x = sat((t - key[0]) / (key[2] if len(key) > 2 else 0.4))
            e = x * x * (3 - 2 * x) + 0.5 * sin(pi * x) * x * (1 - x)
            val = val + (world(key[1]) - val) * e
        sh = hip + B @ V(0.33 * d, 0.872, 0.034)                   # arms do not stretch
        r = val + sway - sh
        n = np.linalg.norm(r)
        return sh + r * min(1.0, 1.3 / max(n, 1e-6))

    def face(self, t):
        e = step(self.k["face"], t)
        if self.talking(t):
            e += "+talk"
        shut = any(a <= t < b for a, b in self.k.get("shut", ()))
        c = (t + self.phase * 1.3) % 3.3
        if e.split("+")[0] not in ("laugh", "blank", "squint", "blink") and (shut or c < 0.13 or (2.2 < c < 2.32 and int(t) % 3 == 0)):
            e += "+shut"
        return e

    def draw(self, m, t):
        s = self.state(t)
        A, B, hip = self.frame(s)
        p, sit = s["p"], s["sit"]
        feet = [(p + A @ V(0.194 * d, 0, 0.056 * d + sit * 0.52), None) for d in (-1, 1)]
        bob, bank_, lean = s["bob"], s["bank"], s["lean"]
        if self.k.get("jump"):
            for a, b, h in self.k["jump"]:
                if a <= t < b:
                    j = h * sin(pi * (t - a) / (b - a))
                    bob += j
                    feet = [(f + up * j * 0.9, n) for f, n in feet]
        if s["gait"]:
            o, dr, dist, stride, w = s["gait"]
            yaw_d = np.arctan2(dr[0], dr[2])
            D = rot(yaw_d)
            ph = dist / stride
            wf = steps(ph, lambda j, d: o + D @ V(0.17 * d, 0, (j + 0.5) * stride))
            feet = [(lerp(f[0], g[0], w), None, D) for f, g in zip(feet, wf)]
            bob += 0.07 * w * sin(ph * pi) ** 2
            bank_ += 0.05 * w * cos(ph * pi)
            lean += 0.04 * w
        hands = [self.hand(i, t, s) for i in (0, 1)]
        return pose(m, t, self.spec, p, s["yaw"], turn=s["turn"], nod=s["nod"], lean=lean, bank=bank_, bob=bob,
                    feet=feet, hands=hands, id=self.name, expression=self.face(t))


class warp:
    """Scale / rotate everything drawn inside the block around a pivot."""

    def __init__(self, m, pivot, scale=1.0, R=np.eye(3), to=None):
        self.m, self.o, self.s, self.R = m, np.asarray(pivot, float), scale, R
        self.to = self.o if to is None else np.asarray(to, float)

    def __enter__(self):
        m = self.m
        self.n, self.eye, self.soles = len(m.v), m.eye, len(m.soles)
        m.eye = self.o + self.R.T @ (m.eye - self.to) / self.s

    def __exit__(self, *a):
        m = self.m
        for i in range(self.n, len(m.v)):
            q = m.v[i]
            q[:, :3] = (q[:, :3] - self.o) * self.s @ self.R.T + self.to
            q[:, 3:6] = q[:, 3:6] @ self.R.T
        m.eye = self.eye
        del m.soles[self.soles:]


# ---------------- props ----------------
# tinted materials: k = 100 + index into TINTS (see SHADER)
TINTS = [(1, 1, 1), (.30, .50, .46), (1.0, .74, .60), (.84, .38, .27), (.40, .22, .17), (.80, .53, .33), (.72, .45, .27),
         (.98, .72, .25), (.20, .15, .34), (.25, .55, .30), (.62, .64, .70), (1.08, .78, .28), (.80, .50, .24),
         (.80, .16, .13), (1.35, .30, .52), (.13, .11, .20), (.96, .88, .76), (.55, .80, .95)]
SHADER = """
void deform(inout vec3 p,inout vec3 n){}
void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit){
    if(k>=100){
        int j=k-100;
        const vec3 T[%d]=vec3[](%s);
        col=T[j]*(col-.067*grit)/ink+.02*grit;
        if(j==5||j==6||j==4)col*=.93+.09*sin(p.x*7.+1.5*sin(p.z*3.)+p.y*9.);
        if(j==14)col+=vec3(.25,.03,.09);
    }
    if(k==42){
        float h=clamp((p.y+1.)/26.,0.,1.);
        col=mix(vec3(.56,.30,.74),vec3(.17,.12,.42),smoothstep(0.,1.,h));
        vec2 g=vec2(atan(p.x+80.,p.z)*7.,p.y*.55);
        if(n.y>.5)g=p.xz*.55;
        vec2 f=fract(g)-.5;
        col+=vec3(.13,.09,.16)*(1.-smoothstep(.13,.16,length(f)));
    }
}
""" % (len(TINTS), ",".join("vec3(%.3f,%.3f,%.3f)" % c for c in TINTS))


_a = np.linspace(0, 2 * pi, 33)
_h = np.stack((16 * np.sin(_a) ** 3, 13 * np.cos(_a) - 5 * np.cos(2 * _a) - 2 * np.cos(3 * _a) - np.cos(4 * _a)), 1) / 16
_f = np.linspace(-pi / 2, pi / 2, 9)
HEART = np.stack([np.column_stack((_h * cos(f) ** 0.6 if abs(f) < 1.57 else _h * 0, np.full(33, 0.42 * sin(f)))) for f in _f])


def heart(m, p, s, R=np.eye(3), c=14):
    m.add(HEART * s @ R.T + p, 100 + c, uv=HEART)


def slice_(m, p, s, R=np.eye(3)):
    """A slice of pizza lying in local XZ, tip toward -Z."""
    rows = []
    for u in (1.0, 0.5, 0.02, 0.0):
        w, h = 0.5 * u * s, 0.05 * s
        z = (u - 0.6) * s
        rows.append([(-w, h, z), (w, h, z), (w, -h, z), (-w, -h, z), (-w, h, z)])
    m.add(np.array(rows) @ R.T + p, 100 + 11)
    a, b = V(-0.52, 0.03, 0.42) * s, V(0.52, 0.03, 0.42) * s
    m.rod(p + R @ a, p + R @ b, 0.095 * s, 100 + 12)
    for x, z in ((0, -0.12), (-0.17, 0.2), (0.2, 0.18)):
        m.ball(p + R @ (V(x, 0.05, z) * s), V(0.1, 0.035, 0.1) * s, 100 + 13, 0, R, n=11, m=6)


def mug(m, p, c=0, steam=None):
    m.shape(p, [0.01, 0.12, 0.14, 0.145, 0.12, 0.115], [0, 0.0, 0.08, 0.27, 0.27, 0.2], 100 + c, n=17)
    m.shape(p, [0.12, 0.01], [0.225, 0.23], 100 + 4, n=15)
    a = np.linspace(-1.2, 1.2, 6)
    q = [p + V(0.13 + 0.09 * cos(x), 0.14 + 0.08 * sin(x), 0) for x in a]
    for u, w in zip(q, q[1:]):
        m.rod(u, w, 0.02, 100 + c, n=7)
    if steam is not None:
        u = (np.arange(5) / 5 + steam * 0.45) % 1
        m.air.emit(np.stack((p[0] + 0.05 * np.sin(u * 7 + steam), p[1] + 0.3 + 0.55 * u, np.full(5, p[2])), 1),
                   0.05 + 0.09 * u, 0.16 * (1 - u), 2, u)


def cat(m, p, yaw, t, look=0.0, eat=0.0, alert=0.0, c=7):
    """Sitting cafe cat: swishing tail, twitching ears, blinking."""
    A = rot(yaw)
    at = lambda x, y, z: p + A @ V(x, y, z)
    br = 1 + 0.025 * sin(t * 2.6)
    m.ball(at(0, 0.27, -0.06), (0.21 * br, 0.27, 0.25), 100 + c, 0, A, n=19, m=12)
    m.ball(at(0, 0.36, 0.08), (0.13, 0.19, 0.13), 100, 0, A, n=15, m=10)
    for d in (-1, 1):
        m.rod(at(0.085 * d, 0.04, 0.17), at(0.08 * d, 0.32, 0.1), 0.05, 100 + c, n=9)
        m.ball(at(0.085 * d, 0.045, 0.2), (0.06, 0.045, 0.085), 100, 0, A, n=11, m=8)
    q = at(0, 0.1, -0.26)
    for j in range(1, 9):
        u = j / 8
        w = at(0.34 * sin(u * 2.2 + 0.5 * sin(t * 2.1)) + 0.12 * u * sin(t * 2.1 - u * 2), 0.08 + 0.42 * u * u, -0.28 - 0.16 * sin(u * 2.4))
        m.rod(q, w, 0.05 - 0.012 * u, 100 + (c if j < 7 else 0), n=9)
        q = w
    H_ = A @ rot(look) @ tilt(0.7 * eat + 0.07 * eat * sin(t * 15) - 0.12 * alert)
    h = at(0, 0.66 - 0.17 * eat + 0.05 * alert, 0.08 + 0.14 * eat)
    k = lambda x, y, z: h + H_ @ V(x, y, z)
    m.ball(h, (0.235, 0.2, 0.2), 100 + c, 0, H_, n=21, m=14)
    m.ball(k(0, -0.06, 0.15), (0.1, 0.065, 0.075), 100, 0, H_, n=13, m=9)
    m.ball(k(0, -0.025, 0.225), (0.026, 0.018, 0.016), 114, 0, H_, n=9, m=7)
    shut = (t * 0.31) % 1 < 0.05 and not alert
    for d in (-1, 1):
        tw = 0.18 * max(0, sin(t * 1.3 + d)) ** 12
        m.shape(k(0.14 * d, 0.13, 0), [0.085, 0.045, 0.004], [0, 0.1, 0.19], 100 + c, 0, H_ @ roll(-d * (0.22 + tw)), 9, 0.6)
        m.ball(k(0.092 * d, 0.03, 0.172), (0.042, 0.006 if shut else 0.05 + 0.012 * alert, 0.024), 115, 0, H_, n=11, m=8)
        if not shut:
            m.ball(k(0.092 * d - 0.012, 0.048, 0.193), (0.014, 0.014, 0.008), 100, 0, H_, n=7, m=5)
        for s in (-0.03, 0.02):
            m.rod(k(0.08 * d, -0.055, 0.19), k(0.3 * d, -0.06 + s, 0.16), 0.0055, 115, n=5)


def clock(m, p, hours):
    m.shape(p, [0.01, 0.46, 0.46, 0.01], [-0.05, -0.05, 0.05, 0.05], 104, 0, tilt(pi / 2), 33)
    m.shape(p + V(0, 0, 0.055), [0.39, 0.01], [0, 0.004], 100, 0, tilt(pi / 2), 33)
    for j in range(12):
        a = j * pi / 6
        m.ball(p + V(0.33 * sin(a), 0.33 * cos(a), 0.065), (0.022, 0.022, 0.008), 115, n=7, m=5)
    for a, l, r in ((hours * pi / 6, 0.19, 0.022), (hours * 2 * pi, 0.29, 0.014)):
        m.rod(p + V(0, 0, 0.075), p + V(l * sin(a), l * cos(a), 0.075), r, 115, n=7)
    m.ball(p + V(0, 0, 0.08), (0.03, 0.03, 0.015), 113, n=9, m=6)


def alarm(m, p, t):
    m.shape(p, [0.01, 0.42, 0.42, 0.3], [0, 0, 0.18, 0.2], 35, n=17)
    m.shape(p, [0.27, 0.27, 0.2, 0.01], [0.2, 0.5, 0.66, 0.72], 52, 0, n=17)
    for d in (0, pi):
        a = t * 7 + d + p[0]
        q = p + V(0, 0.42, 0)
        m.rod(q, q + V(cos(a), 0.1, sin(a)) * 0.75, 0.05, 72, 0, n=8)


def chair(m, o, yaw):
    A = rot(yaw)
    at = lambda x, y, z: o + A @ V(x, y, z)
    m.box(at(0, 0.76, -0.05), (0.86, 0.1, 0.8), 100 + 4, 0, A)
    m.box(at(0, 0.84, -0.05), (0.76, 0.08, 0.7), 100 + 3, 0, A)
    for x in (-0.37, 0.37):
        for z in (-0.4, 0.28):
            m.rod(at(x, 0, z), at(x, 0.76, z), 0.045, 100 + 4, n=8)
        m.rod(at(x, 0.76, -0.42), at(x, 1.72, -0.55), 0.045, 100 + 4, n=8)
    for y in (1.2, 1.6):
        m.box(at(0, y, -0.49 - (y - 1.2) * 0.13), (0.8, 0.2, 0.07), 100 + 4, 0, A)


def table(m, o, r=0.85):
    m.shape(o, [0.01, 0.42, 0.4, 0.09, 0.07, 0.09, 0.3], [0, 0, 0.07, 0.12, 0.6, 1.08, 1.14], 100 + 4, n=21)
    m.shape(o, [0.01, r, r + 0.03, r, 0.01], [1.14, 1.14, 1.18, 1.22, 1.22], 100 + 5, n=41)


# ---------------- sets ----------------
TOP = 1.22                                   # table top height
RC, LC = V(-1.5, 0, -0.3), V(1.5, 0, -0.3)   # the two chairs
RY, LY = 1.05, -1.05
SX, VX = 200.0, -80.0


def cafe(m):
    b = lambda x, y, z, w, h, d, c, R=np.eye(3): m.box(V(x, y, z), V(w, h, d), 100 + c, 0, R)
    for i in range(16):                                              # floor boards
        b(0, -0.1, -5.1 + i * 0.86, 19, 0.2, 0.84, 5 + i % 2)
    m.box(V(0, -0.35, 1.3), V(19, 0.3, 14), 100 + 4)
    m.shape(V(0, 0, 0), [0.01, 2.6, 2.6], [0.012, 0.012, 0.0], 100 + 3, n=49)      # rug
    m.shape(V(0, 0, 0), [0.01, 2.25, 2.25], [0.022, 0.022, 0.0], 100 + 16, n=49)
    m.shape(V(0, 0, 0), [0.01, 2.05, 2.05], [0.032, 0.032, 0.0], 100 + 3, n=49)
    # back wall with a wide window: x -7..-0.2, y 1.5..5.2
    b(-8.25, 4, -5.6, 2.5, 8, 0.3, 2); b(-3.6, 0.75, -5.6, 6.9, 1.5, 0.3, 2)
    b(-3.6, 6.7, -5.6, 6.9, 3.0, 0.3, 2); b(4.65, 4, -5.6, 9.7, 8, 0.3, 2)
    b(-9.4, 4, 0.9, 0.3, 8, 13.2, 2); b(9.4, 4, 0.9, 0.3, 8, 13.2, 2)
    for x, w in ((-8.25, 2.5), (-3.6, 6.9), (4.65, 9.7)):
        b(x, 0.6, -5.42, w, 1.2, 0.1, 1); b(x, 1.22, -5.38, w, 0.1, 0.2, 4); b(x, 0.12, -5.36, w, 0.24, 0.16, 4)
    for s in (-1, 1):
        b(s * 9.22, 0.6, 0.9, 0.1, 1.2, 13.2, 1); b(s * 9.18, 1.22, 0.9, 0.2, 0.1, 13.2, 4)
    for x in (-7.05, -4.75, -2.45, -0.15):
        b(x, 3.35, -5.5, 0.16, 3.8, 0.34, 4)
    b(-3.6, 5.22, -5.5, 7.1, 0.18, 0.4, 4); b(-3.6, 4.1, -5.52, 6.9, 0.09, 0.2, 4)
    b(-3.6, 1.48, -5.25, 7.2, 0.14, 0.7, 4)
    for x, c in ((-6.4, 9), (-1.0, 9)):                               # sill plants
        m.shape(V(x, 1.55, -5.2), [0.01, 0.16, 0.22, 0.2], [0, 0, 0.32, 0.32], 100 + 3, n=15)
        for j in range(9):
            a = j * 2.4
            m.ball(V(x + 0.2 * cos(a), 2.0 + 0.05 * (j % 4), -5.2 + 0.14 * sin(a)), (0.13, 0.24, 0.1), 100 + c, 0, roll(-0.5 * cos(a)), n=9, m=7)
    # counter, back shelves, machine
    b(5.6, 0.62, -2.7, 5.4, 1.24, 0.9, 1); b(5.6, 1.3, -2.7, 5.7, 0.13, 1.15, 5)
    for x in range(5):
        b(3.5 + x * 1.05, 0.65, -2.22, 0.85, 0.85, 0.06, 16)
    for y in (2.7, 3.8):
        b(5.7, y, -5.2, 4.6, 0.1, 0.6, 4)
        for j in range(8):
            x = 3.8 + j * 0.55
            m.shape(V(x, y + 0.06, -5.2), [0.01, 0.15, 0.17, 0.15, 0.08, 0.08], [0, 0, 0.2, 0.42, 0.48, 0.55] if j % 3 else [0, 0, 0.1, 0.24, 0.25, 0.26],
                    100 + (7, 3, 1, 16, 14, 17)[(j + int(y)) % 6], n=13)
    b(7.3, 1.85, -2.8, 1.3, 0.95, 0.75, 10); b(7.3, 2.38, -2.8, 1.45, 0.12, 0.85, 15); b(7.3, 1.6, -2.4, 0.9, 0.3, 0.1, 15)
    m.shape(V(4.2, 1.37, -2.7), [0.01, 0.4, 0.42, 0.01], [0, 0, 0.05, 0.05], 100 + 16, n=21)
    for j in range(5):
        m.ball(V(4.2 + 0.2 * cos(j * 1.26), 1.52, -2.7 + 0.2 * sin(j * 1.26)), (0.15, 0.1, 0.12), 100 + 12, n=11, m=7)
    b(2.2, 3.7, -5.4, 1.7, 2.2, 0.1, 4); b(2.2, 3.7, -5.34, 1.5, 2.0, 0.08, 15)   # menu board
    for j in range(5):
        b(2.05 - 0.1 * (j % 2), 4.35 - j * 0.33, -5.29, 0.9 - 0.2 * (j % 2), 0.07, 0.02, 0)
    # pictures on the side walls
    for z, c in ((-2.5, 17), (0.6, 7), (3.6, 14)):
        for s in (-1, 1):
            b(s * 9.2, 3.6, z, 0.1, 1.5, 1.5, 4); b(s * 9.14, 3.6, z, 0.1, 1.2, 1.2, c)
    # lamps + string lights
    for x, z in ((0, -0.2), (-5.6, -2.6), (5.2, -2.6)):
        y = 5.0
        m.rod(V(x, y + 0.4, z), V(x, 9, z), 0.025, 35)
        m.shape(V(x, y, z), [0.55, 0.42, 0.16, 0.03], [0, 0.22, 0.42, 0.5], 100 + 7, n=25)
        m.ball(V(x, y + 0.02, z), 0.19, 46, n=13, m=9)
    for j in range(23):
        x = -9 + j * 0.82
        y = 6.6 - 0.55 * abs(sin(j * pi / 5.5))
        m.ball(V(x, y, -5.2), 0.085, 46, n=8, m=6)
    table(m, V(0, 0, 0)); chair(m, RC, RY); chair(m, LC, LY)
    table(m, V(-5.7, 0, -2.6), 0.75); chair(m, V(-7.0, 0, -2.8), 1.2); chair(m, V(-4.4, 0, -2.8), -1.2)
    m.shape(V(8.2, 0, 1.2), [0.01, 0.4, 0.5, 0.46], [0, 0, 0.8, 0.8], 100 + 3, n=19)  # floor plant
    for j in range(14):
        a = j * 2.4
        m.ball(V(8.2 + 0.4 * cos(a), 1.3 + 0.11 * j, 1.2 + 0.4 * sin(a)), (0.24, 0.5, 0.12), 100 + 9, 0, rot(a) @ roll(0.7), n=9, m=8)
    # what you see through the window
    a = np.linspace(-34, 30, 40)
    terrain(m, a, np.linspace(-40, -6.2, 24), lambda x, z: 0 * x - 0.1)
    for k, x in enumerate((-15, -6, 3)):
        house(m, V(x, 0, -19 - k % 2), w=7.5, h=6 + k % 3, c=0.3 + 0.2 * k, shop=k % 2 == 0)
    for x, z in ((-9.5, -12), (-1.8, -11.5), (-12, -10)):
        pine(m, V(x, 0, z), 4.2, x)


def street(m):
    terrain(m, np.linspace(SX - 70, SX + 60, 110), np.linspace(-45, 30, 60),
            lambda x, z: 0.35 * np.clip((-z - 3.4) / 1.2, 0, 1) - 0.0)
    for i in range(62):                                            # cleared path
        m.box(V(SX - 46 + i * 1.32, -0.02, -0.1), V(1.26, 0.09, 3.3), 110 if i % 2 else 116)
    for k, x in enumerate(range(-52, 44, 9)):
        house(m, V(SX + x, 0.2, -11 - (k % 2) * 0.9), w=7.6, h=6 + (k * 2 % 3), c=0.12 + 0.2 * (k % 5), shop=k % 2 == 0)
    for x in range(-46, 40, 9):
        m.rod(V(SX + x, 0, -2.6), V(SX + x, 3.9, -2.6), 0.07, 35)
        m.rod(V(SX + x, 3.9, -2.6), V(SX + x + 0.5, 4.1, -2.6), 0.05, 35)
        lantern(m, V(SX + x + 0.5, 3.6, -2.6))
        bank(m, V(SX + x + 3, 0.05, -3.0), (1.5, 0.5, 0.8)); bank(m, V(SX + x + 6, 0.0, 2.9), (1.8, 0.35, 0.8))
        pine(m, V(SX + x + 4.4, 0.2, -4.7), 3.6 + (x % 3) * 0.5, x)
        m.box(V(SX + x + 6.4, 0.62, -3.0), V(1.7, 0.1, 0.55), 100 + 6); m.box(V(SX + x + 6.4, 1.0, -3.26), V(1.7, 0.4, 0.08), 100 + 6)
        m.ball(V(SX + x + 6.4, 0.7, -3.0), (0.8, 0.07, 0.26), 24, n=12, m=6)
        for s in (-0.7, 0.7):
            m.box(V(SX + x + 6.4 + s, 0.3, -3.0), V(0.1, 0.6, 0.5), 35)


    for k, x in enumerate(range(-50, 44, 10)):                      # far side of the street and its end
        house(m, V(SX + x, 0, 21 + k % 2), w=7.6, h=6 + k % 3, c=0.2 + 0.15 * (k % 5), shop=k % 2 == 1)
        for d in (2.0, 7.0):
            pine(m, V(SX + x + d, 0, 14.2 + (k + d) % 2), 3.8 + (k * 3 + d) % 1.6, k)
    for z in (-3, 5, 13):
        house(m, V(SX - 60, 0, z), w=7.6, h=7, c=0.4)
    for z in (-5.5, -2.0, 1.5, 5, 8.5):
        pine(m, V(SX - 53, 0, z), 4.4 + z % 1.7, z)


def void(m):
    q = np.linspace(0, 2 * pi, 49)
    r = np.array([[34 * np.sin(a), y, 34 * np.cos(a)] for y in (-2, 10, 30, 70) for a in q]).reshape(4, 49, 3)
    m.add(r + V(VX, 0, 0), 42)
    m.shape(V(VX, -0.02, 0), [35, 0.01], [0, 0], 42, n=49)
