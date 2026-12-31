"""Model sheet: t=0 heroes, 1 dad, 2 mayor, 3 npcs, 4 generated crowd."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from engine.camera import Shot
from engine.core import V
from engine.scene import Scene
import people as P

def world(m):
    m.shape(V(0, -0.02, 0), [60, 0.01], [0, 0], P.C("#9fd3c0"), n=49)

def animate(m, t):
    n = m.shot
    if n == "heroes":
        for x, L, y, e in ((-1.95, P.DAD, .15, "smile"), (-.65, P.RYU, .08, "smile"), (.6, P.LILY, -.08, "smile"), (1.95, P.MAYOR, -.2, "determined")):
            P.figure(m, t, L, V(x, 0, 0), y, expression=e)
    if n == "dad": P.figure(m, t, P.DAD, V(0, 0, 0), .35, expression="sad")
    if n == "mayor": P.figure(m, t, P.MAYOR, V(0, 0, 0), -.35, expression="smile")
    if n == "npcs":
        for i, L in enumerate(P.NPCS): P.figure(m, t, L, V((i - 3.5) * 1.05, 0, -(i % 2) * .7), 0)
    if n == "crowd":
        for i in range(14): P.figure(m, t, P.npc(i), V((i % 7 - 3) * 1.15 + (i // 7) * .5, 0, -(i // 7) * 1.5), 0)

def S(n, t, e, a, f): return Shot(n, t, [(0, e, a, f), (1, e, a, f)], light="day", shadow=((0, 0, 0), 12))
scene = Scene(length=5, shots=[S("heroes", 0, (0, 1.9, 9.2), (0, 1.62, 0), 27), S("dad", 1, (0, 1.9, 5.2), (0, 1.5, 0), 40), S("mayor", 2, (0, 1.9, 5.4), (0, 1.75, 0), 44),
    S("npcs", 3, (0, 2.3, 11), (0, 1.4, 0), 24), S("crowd", 4, (0, 2.8, 11), (0, 1.1, -.5), 24)], world=world, animate=animate, shader=P.SHADER)
