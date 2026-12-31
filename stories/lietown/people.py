"""Chunky toy people for the "In this town" stories: real sleeves, trousers, shoes and hair.
A look is a plain dict, so a new neighbour is one line - see NPCS and npc(seed)."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from scipy.interpolate import PchipInterpolator

from engine.characters import _material, _skull
from engine.characters.presets import CharacterSpec
from engine.core import V, align, lerp, normals, roll, rot, tilt, unit

# surface patterns, decoded in SHADER
PLAIN, CLOTH, HAIR, PLAID, SKIN, METAL, DENIM, PIN, GLOW, PLANK, BRICK, GLASS, MARBLE, ROOF, GRASS, ROAD, KNIT, LEAF = range(18)


def C(hex_, pat=PLAIN):
    r, g, b = (int(hex_[i:i + 2], 16) >> 3 for i in (1, 3, 5))
    return 1000 + pat * 32768 + (r << 10 | g << 5 | b)


SHADER = """
#define SOFTFACE
void deform(inout vec3 p,inout vec3 n){}
void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit){
    if(k<1000)return;
    int j=k-1000,pat=j/32768;j-=pat*32768;
    vec3 T=vec3(j/1024,(j/32)%32,j%32)/31.;
    vec3 L=(col-.067*grit)/ink;
    L=mix(L,vec3(1.04,1.,.98),.24);
    vec3 q=uvw;
    float h=0.;
    if(pat==1)T*=1.+.035*sin(q.y*150.)*sin((q.x+q.z)*150.);
    if(pat==2){float s=sin(atan(q.x,q.z)*26.+4.*sin(q.y*5.));T*=.97+.045*s;T+=.05*smoothstep(.6,1.,s)*smoothstep(-.2,.7,nl);}
    if(pat==3){
        vec2 g=vec2(atan(q.x,q.z)*2.2,q.y*3.6);
        vec2 f=abs(fract(g)-.5);
        T*=1.-.33*step(.27,f.x);T*=1.-.33*step(.27,f.y);
        vec2 w=abs(fract(g+.5)-.5);
        T=mix(T,vec3(.95,.83,.55),.55*step(min(w.x,w.y*1.),.022));
    }
    if(pat==4)T*=mix(vec3(1.,.93,.92),vec3(1.),smoothstep(-.3,.5,nl));
    if(pat==5){T*=.72+.5*smoothstep(-.2,.9,n.y);T+=.55*smoothstep(.90,.99,nl);}
    if(pat==6){T*=.95+.07*sin((q.x+q.y+q.z)*120.);}
    if(pat==7)T=mix(T,T*1.28+.05,step(.86,abs(fract(atan(q.x,q.z)*4.2)-.5)*2.));
    if(pat==9){float r=floor(q.y*2.3+.02);T*=.90+.14*hash(vec2(r,floor((q.x+q.z)*.4+r*.37)));T*=1.-.28*smoothstep(.42,.49,abs(fract(q.y*2.3+.02)-.5));}
    if(pat==10){
        vec2 t=vec2((q.x+q.z)*1.15,q.y*2.5);t.x+=.5*mod(floor(t.y),2.);
        vec2 r=abs(fract(t)-.5);T*=.86+.2*hash(floor(t)+3.);
        T=mix(T,T*.45+.42,smoothstep(.43,.47,max(r.x-.02,r.y)));
    }
    if(pat==11){
        float g=smoothstep(-.6,.7,q.y+.35*q.x);
        T=mix(T*.62,T*1.12+.06,g);T+=.30*step(abs(q.x*.8-q.y+.15),.09)+.2*step(abs(q.x*.8-q.y-.12),.035);
        L=mix(L,vec3(1.),.62);
    }
    if(pat==12){float m=noise(p.xy*.05+p.z*.03)+.5*noise(p.xy*.13);T*=.97+.05*m;T=mix(T,T*.87,.7*smoothstep(.02,.0,abs(m-.76)));}
    if(pat==13){float r=q.y*3.1;float o=.5*mod(floor(r),2.);T*=.80+.26*fract(r);T*=1.-.22*smoothstep(.43,.5,abs(fract((q.x+q.z)*1.7+o)-.5));}
    if(pat==14){T*=.86+.32*noise(p.xz*.11)+.10*(hash(floor(p.xz*9.))-.5);}
    if(pat==15){T*=.92+.16*noise(p.xz*.09)+.07*(hash(floor(p.xz*22.))-.5);}
    if(pat==16)T*=.86+.16*step(0.,sin(q.x*70.+q.z*70.)*sin(q.y*38.));
    if(pat==17)T*=.80+.42*smoothstep(-.6,1.,n.y)+.06*sin(q.x*31.)*sin(q.y*29.+q.z*17.);
    col=T*L+.02*grit;
    if(pat==8)col=T*1.25+.10;
}
"""


# ---------------- soft shapes ----------------
def ink(m, p, w=0.02):
    """Dark outline: an inflated back-facing shell."""
    n = normals(p)
    m.add(p + w * n, 3, n=n)


def loft(m, o, R, secs, k, e=2.5, n=41, line=0.02, rings=22):
    """Rounded box through sections (height, half width, half depth[, z shift])."""
    a = np.array([(*s, 0)[:4] for s in secs], float)
    y = np.unique(np.concatenate((np.linspace(a[0, 0], a[-1, 0], rings), a[:, 0])))
    q = PchipInterpolator(a[:, 0], a[:, 1:])(y)
    t = np.linspace(0, 2 * pi, n)
    s, c = np.sin(t), np.cos(t)
    r = (np.abs(s) ** e + np.abs(c) ** e) ** (-1 / e)
    p = np.stack((q[:, :1] * r * s, np.repeat(y[:, None], n, 1), q[:, 1:2] * r * c + q[:, 2:]), 2)
    cap = lambda ring: np.stack((ring * V(0.55, 1, 0.55), ring * V(0.01, 1, 0.01)))
    p = np.concatenate((cap(p[0])[::-1], p, cap(p[-1])))
    w = p @ R.T + o
    m.add(w, k, uv=p)
    if line:
        ink(m, w, line)


def tube(m, a, joint, b, r, k, line=0.02, n=17):
    """Bent limb; r is a list of radii from a to b."""
    t = np.linspace(0, 1, 19)[:, None]
    bend = joint - (a + b) * 0.5
    path = a + t * (b - a) + 4 * t * (1 - t) * bend
    ax = unit(b - a + 4 * (1 - 2 * t) * bend)
    x = unit(np.cross(ax, V(0.03, 0.05, 1.0)))
    z = np.cross(x, ax)
    g = np.linspace(0, 2 * pi, n)[None, :, None]
    rr = np.interp(t[:, 0], np.linspace(0, 1, len(r)), r)[:, None, None]
    p = path[:, None] + rr * (x[:, None] * np.sin(g) + z[:, None] * np.cos(g))
    uv = np.stack((np.broadcast_to(np.sin(g[..., 0]) * 0.2, p.shape[:2]), np.broadcast_to(t, p.shape[:2]) * 0.9,
                   np.broadcast_to(np.cos(g[..., 0]) * 0.2, p.shape[:2])), 2)
    if np.einsum("ijk,ijk", normals(p), p - path[:, None]) < 0:
        p, uv = p[:, ::-1], uv[:, ::-1]
    m.add(p, k, uv=uv)
    if line:
        ink(m, p, line)
    return ax


def blob(m, p, s, k, R=np.eye(3), line=0.02, n=23, mm=15):
    m.ball(p, np.asarray(s, float) * np.ones(3), k, 0, R, n, mm)
    if line:
        m.ball(p, np.asarray(s, float) * np.ones(3) + line, 3, 0, R, n, mm)


def lock(m, p, d, L, r, k, flat=1.0, line=0.016, curl=0.0):
    """One tapered strand of hair."""
    h = np.array([0, 0.12, 0.35, 0.62, 0.85, 1.0]) * L
    w = np.array([0.55, 0.9, 1.0, 0.72, 0.36, 0.02]) * r
    A = align(unit(np.asarray(d, float)))
    t = np.linspace(0, 2 * pi, 13)
    q = np.stack((w[:, None] * np.sin(t), np.repeat(h[:, None], 13, 1), w[:, None] * np.cos(t) * flat + curl * (h[:, None] / L) ** 2), 2)
    q = q @ A.T + p
    m.add(q, k, uv=q - p)
    if line:
        ink(m, q, line)


# ---------------- hair ----------------
def shell(m, h, H, k, front=0.27, back=-0.30, side=-0.02, puff=1.0, line=0.018):
    """Skull cap with an adjustable hairline."""
    a = np.linspace(0, 2 * pi, 65)
    c = np.cos(a)
    edge = np.where(c > 0, side + (front - side) * np.abs(c) ** 0.8, side + (back - side) * np.abs(c) ** 0.8)
    u = np.linspace(0, 1, 15)[:, None]
    ang = u * np.arccos(np.clip(edge / 0.545, -0.95, 0.95))
    q = np.stack((0.56 * puff * np.sin(ang) * np.sin(a), 0.548 * puff * np.cos(ang), 0.535 * puff * np.sin(ang) * c), 2)[::-1]
    q = np.concatenate((q[:1] * 0.86, q))
    w = q @ H.T + h
    m.add(w, k, uv=q)
    ink(m, w, line)


def hair(m, h, H, L, t):
    k, s = C(L["hair"], HAIR), L["cut"]
    at = lambda x, y, z: h + H @ V(x, y, z)
    d = lambda x, y, z: H @ V(x, y, z)
    if s == "spiky":
        shell(m, h, H, k, 0.24, -0.34, -0.06, 1.03)
        for a, v, l, r in (((-.34, .36, .33), (.35, -.8, .38), .33, .105), ((-.18, .43, .38), (.45, -.78, .42), .37, .115),
                           ((.02, .44, .39), (.6, -.68, .4), .36, .115), ((.21, .40, .34), (.82, -.46, .33), .31, .1),
                           ((.02, .5, .14), (.22, 1, -.1), .36, .16), ((-.24, .46, .1), (-.5, .85, -.1), .34, .15),
                           ((.27, .44, .06), (.68, .7, -.1), .33, .15), ((-.05, .47, -.2), (.05, .7, -.7), .36, .16),
                           ((-.48, .2, .02), (-.7, -.5, -.05), .26, .1), ((.49, .18, 0), (.75, -.5, -.05), .26, .1),
                           ((-.3, .25, -.38), (-.4, -.2, -.8), .28, .13), ((.28, .25, -.4), (.4, -.2, -.85), .28, .13), ((0, .05, -.5), (0, -.5, -.8), .26, .14)):
            lock(m, at(*a), d(*v), l, r, k)
    elif s == "slick":                                                  # combed straight back, tall and shiny
        shell(m, h, H, k, 0.33, -0.36, -0.02, 1.02)
        blob(m, at(0, 0.40, -0.02), (0.47, 0.27, 0.50), k, H @ tilt(-0.18), 0.018, 33, 17)
        for i in range(7):
            x = -0.33 + i * 0.11
            y = 0.50 - 0.9 * x * x
            lock(m, at(x, y - 0.12, 0.41 - 0.7 * x * x), d(x * 0.3, 0.62, -0.62), 0.42, 0.105, k, 1.0, 0.014)
            lock(m, at(x * 0.95, y + 0.10, 0.34 - 0.6 * x * x), d(x * 0.1, 0.16, -1), 0.78, 0.115, k, 0.8, 0.014)
        for e in (-1, 1):
            for y in (0.20, 0.05, -0.1):
                lock(m, at(0.485 * e, y, 0.16), d(0.10 * e, 0.10, -1), 0.46, 0.085, k)
    elif s == "dad":                                                    # receding, messy, a tuft on top
        shell(m, h, H, k, 0.33, -0.33, -0.07, 1.01)
        for a, v, l, r in (((-.16, .46, .2), (-.35, .6, .55), .22, .09), ((.02, .5, .18), (.15, .75, .5), .26, .1), ((.18, .45, .18), (.6, .5, .4), .2, .09),
                           ((-.48, .12, .03), (-.9, .1, -.1), .17, .1), ((.48, .12, .03), (.9, .1, -.1), .17, .1), ((-.5, -.03, -.05), (-.8, -.4, -.2), .16, .1),
                           ((.5, -.03, -.05), (.8, -.4, -.2), .16, .1), ((0, .42, -.28), (0, .5, -.8), .2, .13), ((-.25, .1, -.44), (-.3, -.3, -.8), .2, .13), ((.25, .1, -.44), (.3, -.3, -.8), .2, .13)):
            lock(m, at(*a), d(*v), l, r, k)
    elif s == "short":
        shell(m, h, H, k, 0.27, -0.32, -0.05, 1.03)
        for i in range(6):
            x = -0.3 + i * 0.12
            lock(m, at(x, 0.40 - 0.4 * x * x, 0.34 - 0.3 * x * x), d(0.75, -0.15 + 0.2 * (i % 2), 0.45), 0.27, 0.105, k)
    elif s == "curly":
        shell(m, h, H, k, 0.24, -0.3, -0.1, 1.0)
        for i in range(34):
            y = 1 - (i + 0.5) / 34 * 1.15
            a = i * 2.39996
            r = (1 - y * y) ** 0.5 if abs(y) < 1 else 0
            p = V(r * sin(a), y, r * cos(a))
            if p[2] > 0.45 and p[1] < 0.42:
                continue
            blob(m, at(*(p * V(0.53, 0.5, 0.5) + V(0, 0.04, -0.02))), 0.145, k, H, 0.014, 11, 8)
    elif s in ("bob", "long", "bun", "pony"):
        shell(m, h, H, k, 0.27, -0.42, -0.16, 1.04)
        for i in range(6):
            x = -0.33 + i * 0.115
            lock(m, at(x, 0.42 - 0.3 * x * x, 0.35 - 0.4 * x * x), d(0.55 - 1.0 * (x + 0.33), -0.85, 0.28), 0.32, 0.1, k, 0.8)
        n = {"bob": 0.5, "long": 0.95}.get(s, 0.34)
        for e in (-1, 1):
            lock(m, at(0.45 * e, 0.16, 0.15), d(0.03 * e, -1, 0.05), min(n + 0.08, 0.72), 0.115, k)
        if s in ("bob", "long"):
            for i in range(9):
                a = pi / 2 + 0.25 + i * (pi - 0.5) / 8
                lock(m, at(0.43 * sin(a), 0.12, 0.42 * cos(a)), d(0.1 * sin(a), -1, 0.1 * cos(a)), n, 0.16, k)
        if s == "bun":
            blob(m, at(0, 0.58, -0.16), 0.23, k, H)
            m.shape(at(0, 0.43, -0.12), [0.17, 0.19, 0.17], [0, 0.03, 0.06], C(L.get("tie", "#e0506a")), 0, H @ tilt(-0.25), 21)
        if s == "pony":
            w = 0.12 * sin(t * 2.1)
            blob(m, at(0, 0.36, -0.5), 0.11, C(L.get("tie", "#e0506a")), H)
            for x in (-0.07, 0.07):
                lock(m, at(x, 0.38, -0.55), d(x * 2 + w, -0.82, -0.55), 0.75, 0.16, k)
    elif s == "cap":
        shell(m, h, H, k, 0.2, -0.34, -0.1, 0.99)
        c = C(L["hat"], CLOTH)
        q = np.linspace(0, 1, 8)
        m.shape(h, 0.575 * np.cos(q * pi / 2) + 0.001, 0.17 + 0.43 * np.sin(q * pi / 2), c, 0, H, 41)
        loft(m, at(0, 0.19, 0.44), H @ tilt(0.12), [(-0.025, 0.40, 0.31), (0.025, 0.40, 0.31)], C(L["hat"]), 2.2, 33, 0.014, 4)
        blob(m, at(0, 0.6, 0), 0.045, c, H, 0.01, 11, 8)
    elif s == "flat":                                                   # flat cap over grey hair
        shell(m, h, H, k, 0.2, -0.33, -0.07, 1.0)
        c = C(L["hat"], PLAID)
        blob(m, at(0, 0.34, 0.04), (0.60, 0.2, 0.62), c, H @ tilt(0.14), 0.018, 33, 17)
        loft(m, at(0, 0.235, 0.52), H @ tilt(0.25), [(-0.03, 0.36, 0.2), (0.03, 0.36, 0.2)], C(L["hat"], CLOTH), 2.2, 29, 0.014, 4)
    elif s == "beanie":
        shell(m, h, H, k, 0.2, -0.34, -0.1, 1.0)
        q = np.linspace(0, 1, 9)
        m.shape(h, 0.585 * np.cos(q * pi / 2) ** 0.8 + 0.001, 0.2 + 0.46 * np.sin(q * pi / 2), C(L["hat"], KNIT), 0, H, 41)
        loft(m, h, H, [(0.15, 0.59, 0.575), (0.2, 0.615, 0.6), (0.29, 0.61, 0.595), (0.32, 0.58, 0.565)], C(L.get("trim", L["hat"]), KNIT), 2.0, 41, 0.016, 6)


# ---------------- whole figure ----------------
@lru_cache(None)
def _spec(name, skin, mouth, cheek, lady):
    return CharacterSpec(name, "idolf" if lady else "idol", skin, hair=skin, cheek=cheek, mouth=mouth, ratio=1.05, band=(1.0, 1.1))


HIP = 0.98


def figure(m, t, L, o, yaw=0.0, turn=0.0, nod=0.0, lean=0.0, bank=0.0, bob=0.0, hands=(None, None), feet=None, expression=None, breathe=True):
    """Draw look L standing at o. hands: world points or None (relaxed). Returns head centre and basis."""
    g = L.get("size", 1.0)
    ph = L.get("seed", len(L["name"])) * 1.3
    o = np.asarray(o, float)
    A = rot(yaw)
    B = A @ roll(bank) @ tilt(lean)
    fat, wide = L.get("fat", 0.0), L.get("wide", 1.0)
    br = 0.012 * sin(t * 2.3 + ph) if breathe else 0
    hip = o + V(0, (HIP + bob) * g, 0)
    P = lambda x, y, z: hip + B @ (V(x, y, z) * g)
    skin = C(L["skin"], SKIN)
    top, pants = L["top"], L.get("pants", ("#3b4a6b", DENIM))
    tk, pk = C(*top), C(*pants)
    sleeve = C(*L.get("sleeve", top))
    lady = L.get("lady", False)
    w = (0.345 if lady else 0.385) * wide
    # legs and shoes
    kind = L.get("bottom", "pants")
    for i, d in enumerate((-1, 1)):
        f, *Fa = (o + A @ V(0.175 * d * g * max(1, wide * 0.95), 0, 0.02 * d * g),) if feet is None else feet[i]
        F = (Fa[-1] if Fa and Fa[-1] is not None else A) @ rot(0.16 * d)
        hipj, ank = P(0.17 * d * wide, 0.03, 0), f + V(0, 0.15 * g, 0) - F @ V(0, 0, 0.03 * g)
        gap = max(0.0, HIP * g * 0.92 - np.linalg.norm(hipj - ank))
        knee = (hipj + ank) / 2 + A @ V(0.02 * d, 0, 0.03 + gap * 0.62)
        if kind == "pants":
            ax = tube(m, hipj, knee, ank, [r * g for r in (0.185, 0.165, 0.142, 0.135)], pk)[-1]
            loft(m, ank - ax * 0.07 * g, align(ax), [(0, 0.13 * g, 0.13 * g), (0.02 * g, 0.152 * g, 0.152 * g), (0.10 * g, 0.152 * g, 0.152 * g), (0.115 * g, 0.12 * g, 0.12 * g)], pk, 2.0, 23, 0.016, 6)
        else:
            tube(m, hipj, knee, ank, [r * g for r in (0.12, 0.105, 0.09, 0.085)], C(L.get("tights", L["skin"]), SKIN))
        sh = C(*L.get("shoes", ("#4a2f27", PLAIN)))
        loft(m, f, F, [(0.0, 0.135 * g, 0.235 * g, 0.075 * g), (0.05 * g, 0.145 * g, 0.245 * g, 0.075 * g), (0.12 * g, 0.13 * g, 0.215 * g, 0.055 * g),
                       (0.2 * g, 0.10 * g, 0.11 * g, -0.02 * g)], sh, 2.3, 25, 0.018, 8)
        loft(m, f, F, [(-0.005, 0.152 * g, 0.255 * g, 0.075 * g), (0.05 * g, 0.152 * g, 0.255 * g, 0.075 * g)], C(L.get("sole", "#f3ead8")), 2.3, 25, 0, 3)
        m.soles.append((f, f + F @ V(0, 0, 0.2)))
    # torso
    zf = 0.12 * fat
    s = [(-0.10, w * 0.72, 0.21), (0.0, w * (0.94 + 0.1 * fat), 0.27 + 0.10 * fat, zf * 0.5), (0.28, w * (0.93 + 0.30 * fat) + br, 0.275 + 0.20 * fat + br, zf),
         (0.55, w * (0.97 + 0.10 * fat) + br, 0.275 + 0.08 * fat + br, zf * 0.4), (0.78, w * 0.98, 0.25), (0.90, w * 0.80, 0.215), (0.97, w * 0.45, 0.16)]
    scale = lambda q: [tuple(np.array(x) * g) for x in q]
    if kind == "pants":
        loft(m, hip, B, scale([(-0.15, w * 0.62, 0.17), (-0.06, w * 0.9, 0.25), (0.08, w * (0.96 + 0.13 * fat), 0.278 + 0.11 * fat, zf * 0.6), (0.13, w * (0.96 + 0.15 * fat), 0.28 + 0.12 * fat, zf * 0.7)]), pk, 2.5)
        s = [(0.05, w * (0.90 + 0.14 * fat), 0.262 + 0.11 * fat, zf * 0.6), (0.085, w * (0.965 + 0.15 * fat) + 0.012, 0.29 + 0.12 * fat, zf * 0.7)] + s[2:]
    else:
        long = L.get("skirt", 0.45)
        loft(m, hip, B, scale([(-long, w * 1.30, 0.42), (-long * 0.5, w * 1.12, 0.35), (0.05, w * 0.92, 0.27), (0.16, w * 0.88, 0.255)]), pk, 2.1)
        s = [(0.06, w * 0.93, 0.27)] + [(y, *r) for y, *r in s[2:]]
        s[1] = (0.28, w * 0.88 + br, 0.255 + br)
    loft(m, hip, B, scale(s), tk, 2.5)
    blob(m, P(0, 0.99, 0.0), np.array((0.125, 0.12, 0.12)) * g, skin, B, 0)
    # head
    H = A @ rot(turn) @ roll(bank * 1.1 + 0.02 * sin(t * 1.7 + ph)) @ tilt(nod + 0.015 * sin(t * 1.3 + ph))
    head = P(0, 1.42, 0.03)
    sp = _spec(L["name"], L["skin"], L.get("mouth", "#7a2f38"), L.get("cheek", "#f28b7d"), lady)
    who, slot = _material(m, sp, expression or L.get("mood", "smile"))
    with scaled(m, head, g):
        _skull(m, head, H, who, sp, slot)
        for d in (-1, 1):
            blob(m, head + H @ V(0.505 * d, -0.05, -0.02), (0.06, 0.095, 0.075), skin, H, 0.016, 13, 9)
        hair(m, head, H, L, t)
        for x in L.get("wear", ()):
            WEAR[x](m, head, H, L, t)
    # arms
    for i, d in enumerate((-1, 1)):
        sh = P(w * 0.93 * d, 0.775, 0)
        rest = P((w + 0.17 + 0.09 * fat) * d, 0.09 + 0.012 * sin(t * 2.1 + ph + d), 0.09)
        q = rest if hands[i] is None else np.asarray(hands[i], float)
        r = q - sh
        n = np.linalg.norm(r)
        reach = 0.86 * g
        q = sh + r * min(1, reach / max(n, 1e-6))
        slack = max(0.0, reach - np.linalg.norm(q - sh))
        elbow = (sh + q) / 2 + B @ V((0.05 + 0.42 * slack) * d, -0.05 - 0.45 * slack, -0.08 - 0.45 * slack)
        ax = tube(m, sh, elbow, q, [r_ * g for r_ in ((0.135, 0.125, 0.108, 0.1) if not lady else (0.115, 0.108, 0.095, 0.09))], sleeve)
        blob(m, sh, 0.137 * g if not lady else 0.117 * g, sleeve, B, 0)
        e = ax[-1]
        cuff = C(*L.get("cuff", top))
        m.shape(q - e * 0.045 * g, np.array([0.09, 0.118, 0.118, 0.09]) * g, np.array([0, 0.0, 0.055, 0.055]) * g, cuff, 0, align(e), 19)
        hc = q + e * 0.075 * g
        G = align(e)
        blob(m, hc, np.array((0.1, 0.115, 0.085)) * g, C(*L["gloves"]) if "gloves" in L else skin, G, 0.016, 17, 12)
        blob(m, hc + B @ V(-0.075 * d, 0.0, 0.06) * g, 0.048 * g, C(*L["gloves"]) if "gloves" in L else skin, B, 0.014, 11, 8)
    for x in L.get("over", ()):
        OVER[x](m, P, B, L, t, w, g, fat)
    return head, H


class scaled:
    def __init__(self, m, o, g):
        self.m, self.o, self.g = m, o, g

    def __enter__(self):
        self.n = len(self.m.v)

    def __exit__(self, *a):
        if self.g != 1:
            for q in self.m.v[self.n:]:
                q[:, :3] = (q[:, :3] - self.o) * self.g + self.o


# ---------------- things worn on the head ----------------
def moustache(m, h, H, L, t):
    k = C(L.get("beard", L["hair"]), HAIR)
    for d in (-1, 1):
        for a, l, r in ((0.10, 0.24, 0.075), (0.42, 0.21, 0.06)):
            lock(m, h + H @ V(0.012 * d, -0.128, 0.485), H @ V(d, -a - 0.1, -0.12), l, r, k, 0.75, 0.012)


def curled(m, h, H, L, t):
    k = C(L.get("beard", L["hair"]), HAIR)
    for d in (-1, 1):
        a = np.linspace(0, 1, 9)
        pts = [h + H @ V(d * (0.02 + 0.24 * u), -0.135 - 0.05 * sin(u * pi) + 0.11 * u ** 3, 0.485 - 0.09 * u * u) for u in a]
        for u, p, q in zip(a, pts, pts[1:]):
            r = 0.036 * (1 - 0.75 * u)
            m.rod(p, q, r, k, 0, 9)
            m.ball(q, r, k, n=9, m=7)


def goatee(m, h, H, L, t):
    k = C(L.get("beard", L["hair"]), HAIR)
    lock(m, h + H @ V(0, -0.36, 0.36), H @ V(0, -0.9, 0.42), 0.25, 0.10, k, 0.8, 0.012)


def beard(m, h, H, L, t):
    k = C(L.get("beard", L["hair"]), HAIR)
    for i in range(11):
        a = -1.35 + i * 0.27
        lock(m, h + H @ V(0.44 * sin(a), -0.21 - 0.09 * cos(a), 0.41 * cos(a)), H @ V(0.25 * sin(a), -1, 0.22 * cos(a)), 0.32 + 0.08 * cos(a), 0.12, k)
    moustache(m, h, H, L, t)


def brows(m, h, H, L, t):
    """Heavy eyebrows; positive tilt = kind and worried, negative = stern."""
    k, s = C(L.get("beard", L["hair"]), HAIR), L.get("brow", 0.2)
    for d in (-1, 1):
        lock(m, h + H @ V(0.055 * d, 0.115 + 0.03 * s, 0.487), H @ V(d, -s, -0.22), 0.22, 0.042, k, 0.6, 0.009)


def glasses(m, h, H, L, t):
    k = C(L.get("frames", "#2c2433"))
    for d in (-1, 1):
        c = h + H @ V(0.155 * d, -0.045, 0.50)
        R = H @ rot(0.22 * d)
        q = [c + R @ V(0.118 * cos(a), 0.112 * sin(a), 0) for a in np.linspace(0, 2 * pi, 21)]
        for a, b in zip(q, q[1:]):
            m.rod(a, b, 0.014, k, 0, 7)
        m.rod(c + R @ V(0.118 * d, 0.02, 0), h + H @ V(0.51 * d, 0.0, 0.02), 0.013, k, 0, 7)
    m.rod(h + H @ V(-0.045, -0.03, 0.51), h + H @ V(0.045, -0.03, 0.51), 0.014, k, 0, 7)


def wrinkles(m, h, H, L, t):
    for d in (-1, 1):
        for y in (-0.135,):
            m.rod(h + H @ V(0.1 * d, y, 0.472), h + H @ V(0.2 * d, y + 0.012, 0.438), 0.007, C(L.get("line", "#b9745a")), 0, 6)


def bow(m, h, H, L, t):
    k = C(L.get("tie", "#e0506a"), CLOTH)
    c = h + H @ V(0.3, 0.42, 0.24)
    for d in (-1, 1):
        blob(m, c + H @ V(0.11 * d, 0.02, 0), (0.115, 0.08, 0.05), k, H @ roll(0.35 * d), 0.013, 15, 10)
    blob(m, c, 0.05, k, H, 0.013, 11, 8)


WEAR = dict(moustache=moustache, curled=curled, goatee=goatee, beard=beard, brows=brows, glasses=glasses, wrinkles=wrinkles, bow=bow)


# ---------------- things worn on the body ----------------
def _front(w, fat, x, y):
    """Depth of the chest at (x, y), so that details sit on the cloth."""
    y = np.clip(y, 0.05, 0.95)
    rx = np.interp(y, [0, .28, .55, .78, .9], [w * (.96 + .12 * fat), w * (.93 + .3 * fat), w * (.97 + .1 * fat), w * .98, w * .8])
    rz = np.interp(y, [0, .28, .55, .78, .9], [.28 + .1 * fat, .275 + .2 * fat, .275 + .08 * fat, .25, .215])
    z0 = np.interp(y, [0, .28, .55, .78], [.06 * fat, .12 * fat, .05 * fat, 0])
    return z0 + rz * max(0.0, 1 - min(1, abs(x) / rx) ** 2.5) ** 0.4


def patch(m, P, B, w, fat, pts, k, off=0.012, nx=9, ny=9, g=1, back=False):
    """Cloth panel lying on the torso; pts(u,v) -> (x, y)."""
    q = np.empty((ny, nx, 3))
    uv = np.empty((ny, nx, 3))
    s = -1 if back else 1
    for i, v in enumerate(np.linspace(0, 1, ny)):
        for j, u in enumerate(np.linspace(0, 1, nx)):
            x, y = pts(u, v)
            z = _front(w, 0 if back else fat, x, y) + off
            q[i, j] = P(x * s, y, z * s)
            uv[i, j] = x, y, z
    n = normals(q, False)
    if (n @ B[:, 2]).sum() * s < 0:
        q, uv = q[:, ::-1], uv[:, ::-1]
    m.add(q, k, uv=uv, closed=False)


def button(m, P, B, w, fat, x, y, k, r=0.026):
    m.ball(P(x, y, _front(w, fat, x, y) + 0.022), (r, r, 0.014), k, 0, B, 11, 7)


def overalls(m, P, B, L, t, w, g, fat):
    k = C(*L["pants"])
    patch(m, P, B, w, fat, lambda u, v: ((u - .5) * lerp(0.66, 0.44, v), 0.08 + 0.55 * v), k, 0.02)
    patch(m, P, B, w, fat, lambda u, v: ((u - .5) * 0.2, 0.40 + 0.14 * v), C(L.get("pocket", "#5e7fae"), DENIM), 0.03, 5, 5)
    gold_ = C("#f0bf4a", METAL)
    for d in (-1, 1):
        path = [P(d * 0.17, 0.60, _front(w, fat, 0.17, 0.60) + 0.035)] + [P(d * lerp(0.18, 0.2, v), y, z) for v, (y, z) in enumerate(((0.78, 0.275), (0.905, 0.17), (0.945, 0.02), (0.89, -0.17), (0.70, -0.27)))]
        ribbon(m, path, B[:, 0], 0.042 * g, k)
        button(m, P, B, w, fat, d * 0.17, 0.585, gold_, 0.036)
    patch(m, P, B, w, 0, lambda u, v: ((u - .5) * 0.5, 0.08 + 0.5 * v), k, 0.02, back=True)


def ribbon(m, path, side, hw, k, thick=0.012):
    path = np.array(path)
    n = len(path)
    t = np.linspace(0, n - 1, n * 5)
    p = PchipInterpolator(np.arange(n), path)(t)
    q = np.stack((p - side * hw, p + side * hw), 1)
    nrm = unit(np.cross(np.gradient(p, axis=0), side))
    f = np.sign(np.einsum("ij,ij->i", nrm, p - path.mean(0)).sum()) or 1
    for s in (1, -1):
        m.add((q + nrm[:, None] * thick * s)[:, ::int(s)], k, uv=np.stack((q[..., 0] * 0, np.repeat(t[:, None], 2, 1) * 0.2, q[..., 0] * 0), 2), n=np.repeat(nrm[:, None], 2, 1) * s * f, closed=False)


def suit(m, P, B, L, t, w, g, fat):
    """Open jacket front: shirt, tie, lapels, buttons, pocket square."""
    patch(m, P, B, w, fat, lambda u, v: ((u - .5) * 2 * lerp(0.015, 0.155, v ** 0.8), lerp(0.36, 0.93, v)), C(L.get("shirt", "#fdfbf5")), 0.012)
    patch(m, P, B, w, fat, lambda u, v: ((u - .5) * 2 * (0.02 + 0.045 * sin(pi * min(1, 1.25 - v * 1.1)) if v < 0.9 else 0.04), lerp(0.36, 0.92, v)), C(L.get("tie", "#b3202e"), CLOTH), 0.03)
    lp = C(L.get("lapel", "#1c1a2b"))
    for d in (-1, 1):
        patch(m, P, B, w, fat, lambda u, v, d=d: (d * (lerp(0.012, 0.15, v ** 0.8) + (u if d > 0 else 1 - u) * lerp(0.02, 0.125, min(1, v * 1.5) if v < 0.72 else 1 - (v - 0.72) * 2.2)), lerp(0.34, 0.95, v)), lp, 0.032, 7, 13)
    for y in (0.27, 0.15):
        button(m, P, B, w, fat, 0.03, y, C("#f0bf4a", METAL), 0.028)
    if L.get("square"):
        patch(m, P, B, w, fat, lambda u, v: (0.21 + (u - .5) * 0.11 * (1 - 0.6 * v), 0.60 + 0.07 * v), C(L["square"]), 0.03, 5, 4)


def sash(m, P, B, L, t, w, g, fat):
    k = C(L.get("sash", "#c22233"), CLOTH)
    for off, wd, kk in ((0.036, 0.062, C("#f0bf4a", METAL)), (0.045, 0.046, k)):
        patch(m, P, B, w, fat, lambda u, v: ((lerp(0.30, -0.33, v)) + (u - .5) * 2 * wd * 0.75, lerp(0.88, 0.12, v) - (u - .5) * 2 * wd * 0.75), kk, off, 4, 23)
    c = P(-0.27, 0.155, _front(w, fat, -0.27, 0.155) + 0.07)
    for i in range(10):
        a = i * pi / 5
        m.ball(c + B @ V(0.075 * cos(a), 0.075 * sin(a), 0), (0.032, 0.032, 0.014), k, 0, B, 9, 6)
    m.ball(c, (0.068, 0.068, 0.022), C("#f6cf5e", METAL), 0, B, 17, 9)


def chain(m, P, B, L, t, w, g, fat):
    """Mayor's chain of office."""
    k = C("#f3c14b", METAL)
    n = 17
    for i in range(n):
        u = i / (n - 1) * 2 - 1
        x, y = 0.245 * u if abs(u) < 0.999 else 0.245 * u, 0.47 + 0.45 * abs(u) ** 1.7
        m.ball(P(x, y, _front(w, fat, x, y) + 0.058), (0.034, 0.034, 0.02), k, 0, B @ roll(-u), 11, 7)
    c = P(0, 0.40, _front(w, fat, 0, 0.40) + 0.065)
    m.shape(c, [0.005, 0.105, 0.105, 0.005], [-0.014, -0.014, 0.014, 0.014], k, 0, B @ tilt(pi / 2), 25)
    for i in range(5):
        a = pi / 2 + i * 2 * pi / 5
        lock(m, c + B @ V(0, 0, 0.018), B @ V(cos(a), sin(a), 0), 0.082, 0.026, C("#b3202e"), 0.5, 0)


def hoodie(m, P, B, L, t, w, g, fat):
    k = C(*L["top"])
    loft(m, P(0, 0.86, -0.06), B, [(0, 0.25 * g, 0.24 * g), (0.07 * g, 0.29 * g, 0.27 * g), (0.15 * g, 0.24 * g, 0.22 * g)], k, 2.1, 33, 0.016, 8)
    patch(m, P, B, w, fat, lambda u, v: ((u - .5) * lerp(0.46, 0.3, v), 0.13 + 0.17 * v), C(L.get("trim", "#ffffff"), CLOTH) if L.get("pock") else k, 0.022, 7, 5)
    for d in (-1, 1):
        m.rod(P(0.07 * d, 0.88, 0.225), P(0.075 * d, 0.66 - 0.03 * d, _front(w, fat, 0.075, 0.66) + 0.025), 0.013, C(L.get("trim", "#ffffff")), 0, 7)
        m.ball(P(0.075 * d, 0.65 - 0.03 * d, _front(w, fat, 0.075, 0.65) + 0.025), 0.02, C(L.get("trim", "#ffffff")), n=9, m=6)
    if L.get("logo"):
        for i in range(5):
            a = pi / 2 + i * 2 * pi / 5
            lock(m, P(0.0, 0.50, _front(w, fat, 0, 0.5) + 0.012), B @ V(cos(a), sin(a), 0), 0.1, 0.035, C(L["logo"]), 0.4, 0)


def collar(m, P, B, L, t, w, g, fat):
    k = C(L.get("collar", "#ffffff"), CLOTH)
    for d in (-1, 1):
        patch(m, P, B, w, fat, lambda u, v, d=d: (d * (0.015 + (u if d > 0 else 1 - u) * 0.15), 0.94 - (0.13 if v > 0 else 0) * v * (1 - 0.45 * (u if d > 0 else 1 - u))), k, 0.03, 5, 4)
    for y in (0.72, 0.55, 0.38, 0.21):
        button(m, P, B, w, fat, 0, y, C(L.get("btn", "#ffffff")), 0.02)


def apron(m, P, B, L, t, w, g, fat):
    k = C(L.get("apron", "#fff4df"), CLOTH)
    patch(m, P, B, w, fat, lambda u, v: ((u - .5) * lerp(0.6, 0.38, v), 0.07 + 0.65 * v), k, 0.024 + 0.05 * fat, 15, 15)
    for d in (-1, 1):
        ribbon(m, [P(d * 0.17, 0.70, _front(w, fat, .17, .7) + 0.03), P(d * 0.17, 0.85, 0.24), P(d * 0.13, 0.95, 0.08)], B[:, 0], 0.026 * g, k)


def scarf(m, P, B, L, t, w, g, fat):
    k = C(L.get("scarf", "#e0506a"), KNIT)
    loft(m, P(0, 0.88, 0), B, [(0, 0.22, 0.2), (0.06, 0.265, 0.245), (0.14, 0.23, 0.21)], k, 2.0, 31, 0.016, 7)
    loft(m, P(0.13, 0.50, _front(w, fat, .13, .6) + 0.05), B @ roll(0.08), [(0, 0.075, 0.03), (0.4, 0.07, 0.035)], k, 3, 21, 0.014, 5)


OVER = dict(overalls=overalls, suit=suit, sash=sash, chain=chain, hoodie=hoodie, collar=collar, apron=apron, scarf=scarf)

# ---------------- the cast ----------------
RYU = dict(name="Ryu", skin="#f6cfae", cut="spiky", hair="#f4f4fa", top=("#26242f", CLOTH), pants=("#3d5a8c", DENIM), shoes=("#d8323f", PLAIN), over=("hoodie",),
           trim="#ffffff", logo="#d8323f", size=0.96, mouth="#7a2f38")
DAD = dict(name="Dad", skin="#e9b48c", cut="dad", hair="#6b4a35", top=("#b8443a", PLAID), pants=("#46689c", DENIM), shoes=("#7a4a2c", PLAIN), sole="#3a2a24",
           over=("overalls",), wear=("moustache", "brows", "wrinkles"), brow=0.35, fat=0.55, wide=1.12, cuff=("#e9b48c", SKIN), cheek="#e87f6c", size=1.03)
MAYOR = dict(name="Mayor", skin="#f3c9a8", cut="slick", hair="#eeeef6", top=("#2b2748", PIN), pants=("#2b2748", PIN), shoes=("#17141f", PLAIN), sole="#0f0d14",
             over=("suit", "chain"), wear=("curled", "goatee", "brows"), brow=-0.5, wide=1.14, size=1.14, square="#c22233", cuff=("#fdfbf5", PLAIN), tie="#8b1a2b", lapel="#17142b", gloves=("#fdfbf5", PLAIN), mood="smile")
LILY = dict(name="Lily", lady=True, skin="#ffd9c4", cut="pony", hair="#f5cd5a", top=("#f4e6cf", KNIT), pants=("#2f3152", PLAID), bottom="skirt", skirt=0.36, tights="#2b2b35",
            shoes=("#7b3f2f", PLAIN), wear=("bow",), tie="#ff7fa6", size=0.93, mouth="#e0507a", cheek="#ff9a9a")

NPCS = [
    dict(name="Baker", skin="#f0bd96", cut="short", hair="#4a2c20", top=("#fdf6ea", CLOTH), pants=("#5a6b8a", CLOTH), over=("collar", "apron"), apron="#f2a65a", wear=("beard",), fat=0.7, wide=1.1),
    dict(name="Reporter", lady=True, skin="#8a5a3c", cut="bob", hair="#241a1c", top=("#e8b23a", CLOTH), pants=("#3b3348", CLOTH), over=("collar",), collar="#fff6e0", wear=("glasses",), shoes=("#d8323f", PLAIN)),
    dict(name="Granny", lady=True, skin="#ffdcc6", cut="bun", hair="#d9d6de", top=("#a978c9", KNIT), pants=("#6b4a86", CLOTH), bottom="skirt", skirt=0.62, wear=("glasses",), frames="#c79a3a", over=("scarf",), scarf="#f2b8c6", size=0.84, tie="#a978c9"),
    dict(name="Kid", skin="#ffd2ac", cut="cap", hair="#8a4b2a", hat="#2f86d6", top=("#46b17c", CLOTH), pants=("#c79a5c", CLOTH), over=("hoodie",), size=0.72, shoes=("#ffffff", PLAIN), sole="#d8323f"),
    dict(name="Student", lady=True, skin="#c98d62", cut="long", hair="#5a2a35", top=("#ff8f6b", CLOTH), pants=("#3d5a8c", DENIM), over=("hoodie",), size=0.92),
    dict(name="Worker", skin="#5f3d2b", cut="curly", hair="#1d1517", top=("#f0822e", CLOTH), pants=("#33405c", DENIM), over=("collar",), collar="#ffd98a", wide=1.12, size=1.04),
    dict(name="Grandpa", skin="#f2c5a5", cut="flat", hair="#e2dfe4", hat="#8d7a5c", top=("#5f7d5a", KNIT), pants=("#7a6650", CLOTH), over=("collar",), collar="#fff6e0", wear=("moustache", "brows", "glasses"), brow=0.3, size=0.9, fat=0.3),
    dict(name="Skater", skin="#ffdcc2", cut="beanie", hair="#c9603f", hat="#7a4fd0", trim="#f2c84b", top=("#f2c84b", CLOTH), pants=("#2c2b38", DENIM), over=("scarf",), scarf="#7a4fd0"),
]


def npc(seed):
    """Endless neighbours: the same seed is always the same person."""
    r = np.random.default_rng(seed)
    c = lambda *a: a[r.integers(len(a))]
    lady = bool(r.random() < 0.5)
    L = dict(name=f"npc{seed}", seed=seed, lady=lady, skin=c("#ffdcc6", "#f3c9a8", "#e0a67c", "#c98d62", "#8a5a3c", "#5f3d2b"), hair=c("#241a1c", "#4a2c20", "#8a4b2a", "#c9803f", "#e9c46a", "#d9d6de", "#9c3b2e"),
             cut=c("bob", "long", "bun", "pony", "curly") if lady else c("short", "curly", "dad", "cap", "beanie", "short", "flat"), hat=c("#2f86d6", "#d8323f", "#7a4fd0", "#3f9d6b", "#e8873a"),
             top=(c("#e85d5d", "#f2a03d", "#f4d35e", "#53b27a", "#3f9fcf", "#6a6fd0", "#c56fb8", "#f5efe2"), c(CLOTH, CLOTH, KNIT, PLAID)), pants=(c("#3d5a8c", "#2c2b38", "#7a6650", "#5b6e4f", "#8c4b4b"), DENIM),
             shoes=(c("#ffffff", "#4a2f27", "#d8323f", "#2c2433"), PLAIN), over=(c("hoodie", "collar", "collar", "scarf", "apron"),), scarf=c("#e0506a", "#3f9fcf", "#f4d35e"), size=r.uniform(0.84, 1.06), wide=r.uniform(0.94, 1.14), fat=max(0, r.uniform(-0.6, 0.7)) if not lady else 0,
             trim=c("#ffffff", "#ffe9a8"), tie=c("#e0506a", "#3f9fcf", "#f4d35e"))
    if lady and r.random() < 0.5:
        L.update(bottom="skirt", skirt=r.uniform(0.32, 0.6))
    if not lady and r.random() < 0.45:
        L["wear"] = (c("beard", "moustache", "glasses"),)
    elif r.random() < 0.3:
        L["wear"] = ("glasses",)
    return L
