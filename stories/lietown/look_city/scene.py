"""Location sheet for the town."""
import sys
from math import pi
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.camera import Shot
from engine.core import V
from engine.scene import Scene
import city, people as P

def animate(m, t):
    f = lambda L, x, z, y, **k: P.figure(m, t, L, V(x, 0.04, z), y, **k)
    if m.shot not in ("grown",): city.cottage(m, city.HOME)
    if m.shot in ("home", "street"):
        f(P.DAD, -.75, -3.2, .15); f(P.RYU, .65, -3.0, -.1)
        for i, (x, z, y) in enumerate(((-7.6, -3.1, 1.2), (7.2, -3.3, -1.3), (5.9, -3.0, 1.5), (-9.5, -3.4, -1.0), (3.6, 6.4, 2.9), (-4.4, 6.6, 3.3))): f(P.NPCS[i], x, z, y)
    if m.shot in ("hall", "mayor"):
        P.figure(m, t, P.MAYOR, city.HALL + V(0, .8, -5.6), pi, expression="smile")
        for i in range(12): f(P.npc(i), (i % 6 - 2.5) * 1.5 + (i // 6) * .6, 31.5 - (i // 6) * 1.6, 0)

    if m.shot == "grown":
        y = city.stack(m, city.HOME, 34, 8, 6.2, 5.0, wobble=1.3, lit=.35)[1]
        city.cottage(m, city.HOME + V(0, y - .1, 0))
        for i, (x, z) in enumerate(((-1.6, 1.0), (-.4, 1.7), (.9, 1.2), (2.0, 2.2), (-2.6, 2.4))): f(P.NPCS[(i * 3) % 8], x, z, pi + .2 * x, nod=-.45, expression="surprised", hands=(None, None))


def world(m):
    city.town(m, home=False)


def S(n, t, e, a, fv, c, s=26, light="noon"): return Shot(n, t, [(0, e, a, fv), (1, e, a, fv)], light=light, shadow=(c, s))
scene = Scene(length=6, shots=[S("home", 0, (1.5, 1.9, 5.8), (-.1, 3.9, -9), 60, (0, 0, -5), 26, "day"), S("street", 1, (9.5, 3.4, 4.4), (-7, 5.2, -7.5), 66, (0, 0, -2), 30, "day"),
    S("hall", 2, (2.6, 1.6, 22.5), (0, 14.5, 46), 74, (0, 0, 38), 34, "plaza"), S("mayor", 3, (1.4, 2.5, 34.6), (0, 2.9, 41), 48, (0, 0, 40), 14, "plaza"),
    S("wide", 4, (-7, 31, 41), (1.2, 7, -9), 50, (0, 0, 2), 48, "day"),
    S("grown", 5, (6.5, 1.3, 13.5), (-.2, 21, -9), 84, (0, 0, -4), 30, "day")], world=world, animate=animate, shader=P.SHADER)
