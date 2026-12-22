"""The day your crush could hear your thoughts - 4:16, eight scenes, every line of the narration is acted out."""
import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit
from kit import LC, LY, RC, RY, SX, TOP, VX, Actor, H, heart, kf, mug, slice_, warp

from engine.camera import Shot
from engine.core import V, ease, lerp, rot, roll, sat, tilt
from engine.effects import slab
from engine.scene import Scene

END = 256.7
S = V(SX, 0, 0)
CAFE = [(0, 45.2), (49.7, 59.9), (70.77, 107.0), (114.2, 144.6), (228.1, END)]
FLASH = (107.0, 114.2)                                    # flashback to the first day


def where(t):
    if 45.2 <= t < 49.7 or 59.9 <= t < 70.77:
        return "void"
    if FLASH[0] <= t < FLASH[1]:
        return "flash"
    return "street" if 144.6 <= t < 228.1 else "cafe"


# ================= cafe, scenes 1-4 =================
CUP_R, CUP_L = V(-0.36, TOP, 0.2), V(0.42, TOP, 0.2)
STAND_L = V(1.95, 0, 0.75)
sipR = [(4.2, "cup"), (5.4, "sip"), (7.4, "cup"), (8.6, "table")]

ryu1 = Actor(kit.ryu, "ryu",
    pos=[(0, RC)], move=[(142.5, 143.4, V(-1.3, 0, 0.75))], sit=[(0, 1.0), (142.5, 0.0, 0.7)],
    yaw=[(0, RY), (7.2, 1.5), (13.2, RY), (15.0, 1.45), (18.6, RY), (74, 0.9), (76, RY), (139.5, 1.2)],
    turn=[(0, 0), (2.4, -0.55, 0.8), (4.3, 0.1), (7.3, 0.35), (12.4, -0.6), (14.8, 0.3), (19, 0.1), (21.0, -0.35), (24.5, 0.1), (33.4, 0), (36, -0.4),
          (38.3, 0.1), (71.5, -0.6), (72.6, 0.5), (74, -0.2), (78, 0), (92, -0.45), (98.4, 0), (102, 0.2), (118, 0), (125.5, 0.1), (130.5, -0.5), (133.4, 0.25)],
    nod=[(0, 0), (1.0, 0.18), (3.6, 0.22), (5.4, -0.12), (7.2, -0.03), (12.4, 0.28), (14.8, -0.06), (22, 0.15), (24.8, -0.05), (33.3, -0.16), (38.2, 0.12), (40.5, 0),
         (42.8, 0.1), (50, 0.02), (55, -0.1), (72, 0.2), (74, -0.2), (76.7, 0.05), (82.8, 0.3), (85.6, -0.1), (90, 0), (98.8, -0.15), (103, 0.12), (115, 0.1), (125.5, -0.08), (130.4, 0.38), (135.6, -0.1)],
    lean=[(0, 0), (1.0, 0.12), (5.4, 0), (12.4, 0.2), (14.8, 0), (33.3, -0.3, 0.2), (36, -0.05), (47, 0.2), (50, 0.28), (55, -0.12), (74, 0.05), (82.8, 0.1), (85.4, 0), (90.2, -0.25), (98.4, 0),
          (99.4, 0.25), (101.6, 0.05), (125.5, 0.16), (127.8, 0), (130.4, 0.32), (133.3, 0), (135.7, 0.3), (139.2, 0.05), (142.6, 0.12)],
    bob=[(0, 0), (33.3, 0.14, 0.15), (33.7, 0, 0.2), (82.8, -0.62, 1.9), (85.4, 0.06, 0.4), (86.2, 0)],
    shake=[(0, 0), (42.8, 0.12), (45, 0), (73.9, 0.4), (75.6, 0), (79.2, 0.2), (80, 0), (94.7, 0.16), (97.6, 0), (128, 0.14), (129.6, 0)],
    L=[(0, "table")] + sipR + [(13, "rest"), (14.8, "table"), (20, "chest"), (23, "table"), (25, "wave"), (26.6, "table"), (33.3, "open", 0.18), (35.8, "face"), (38.4, "table"),
       (42.8, "head"), (50, "table"), (55, "chest"), (57.5, "table"), (71.6, "chin"), (74, "head", 0.2), (76.8, "table"), (79.1, "face"), (81.8, "table"), (85.5, "sign", 0.3), (89.9, "chest"), (94.7, "head"),
       (98.2, "face", 0.2), (99.5, V(-1.15, 2.98, 0.3), 0.3), (100.5, V(-0.62, 2.84, 0.5), 0.3), (102.0, "reach", 0.4), (104, "head"), (106, "table"), (114.2, "face"), (117, "table"), (125.6, "open"), (127.8, "throat"), (130.4, "table"), (135.7, "reach"), (138, "table")],
    R=[(0, "table")] + sipR + [(9.6, "hair"), (11.6, "table"), (20, "table"), (33.3, "open", 0.18), (35.8, "face"), (38.4, "table"),
       (42.8, "head"), (50, "table"), (71.6, "table"), (74, "head", 0.2), (76.8, "table"), (79.1, "face"), (81.8, "table"), (85.5, "sign", 0.3), (89.9, "table"), (94.7, "head"),
       (98.2, "face", 0.2), (99.4, V(-0.9, 2.98, 0.0), 0.3), (100.4, V(-0.42, 2.8, 0.15), 0.3), (102.0, "reach", 0.4), (104, "head"), (106, "table"), (114.2, "face"), (117, "table"), (125.6, "open"), (128.4, "open"), (130.4, "table"),
       (135.7, "reach"), (138, "table"), (143.0, lambda t: lily1.hand(0, t))],
    talk=[(125.8, 127.0), (128.6, 129.3)],
    shut=[(5.6, 7.0), (103.2, 104.6), (131.2, 133)],
    face=[(0, "neutral"), (5.2, "smile"), (7.3, "blush"), (12.3, "sad"), (14.8, "surprised"), (18.5, "blush"), (24.9, "smile"), (29.4, "smile"), (33.3, "surprised"), (38.3, "blush"),
          (42.8, "surprised"), (47, "determined"), (52, "surprised"), (55, "blush"), (71, "blush"), (74, "surprised"), (76.7, "smile"), (79.1, "blush"), (82.8, "sad"), (85.4, "determined"), (90.2, "blush"), (94.7, "surprised"),
          (98.5, "surprised"), (103, "sad"), (114.2, "blush"), (120, "sad"), (125.5, "surprised"), (130.4, "sad"), (133.3, "surprised"), (139.2, "surprised"), (142.6, "blush")])

lily1 = Actor(kit.lily, "lily",
    pos=[(0, V(4.9, 0, -1.55))], move=[(16.4, 19.7, STAND_L), (19.8, 20.6, LC), (133.3, 134.3, STAND_L + V(0.1, 0, 0.1)), (135.7, 137.2, V(2.75, 0, 1.0)), (139.0, 140.2, V(0.62, 0, 1.12))],
    sit=[(0, 0), (19.8, 1.0), (133.2, 0.0, 0.6)],
    yaw=[(0, pi - 0.5), (14.6, -0.95), (16.2, -0.9), (19.7, LY), (135.5, 0.9), (138.6, -1.2), (140.2, -1.35)],
    turn=[(0, 0), (3, 0.5), (5.5, -0.3), (9, 0.4), (14.6, -0.1), (22, 0.15), (27.6, 0), (50, 0.05), (77, -0.1), (79.9, 0.25), (82, 0), (90, 0.1), (100, 0.2), (103, 0), (117, 0.25), (120, 0), (128, 0.15), (136, -0.5), (138.7, 0.1)],
    nod=[(0, 0), (9, 0.1), (14.6, -0.05), (24, 0.12), (27.4, -0.05), (52, 0.05), (55, -0.1), (79.8, -0.05), (90.3, 0.05), (99.5, -0.3), (102.2, 0.12), (117, 0.22), (121, 0.05), (123.5, 0.08), (139.5, 0)],
    lean=[(0, 0), (22, 0.12), (26, 0), (28.9, 0.12), (33, 0), (54.9, 0.3), (58.5, 0.1), (79.6, 0.18), (82.8, 0), (83.4, 0.35), (85.5, 0), (90.2, 0.42), (97, 0.1), (102, 0), (123.2, 0.32), (126.5, 0.1), (133.2, 0), (139.4, 0.18)],
    bank=[(0, 0), (29.3, 0.1), (33, 0), (54.9, -0.12), (59, 0), (79.8, 0.16), (82, 0), (90.2, 0.1), (95, -0.08), (99, 0), (123.4, 0.1), (126, 0)],
    bounce=[(0, 0), (55.2, 1.0), (58.8, 0), (86.8, 0.8), (89.4, 0)],
    L=[(0, "table"), (14.7, "wave"), (16.2, "rest"), (22, "chest"), (25, "rest"), (27.5, "table"), (29.4, "open"), (32.8, "table"), (55, "clap"), (56.0, "chest"), (57.4, "clap"), (59, "table"), (71, "chin"), (77.8, "table"), (86.9, "belly"), (90.2, "chin"),
       (98.2, "table"), (102.0, "chest"), (133.2, "rest"), (139.4, "offer"), (143, "offer")],
    R=[(0, "table"), (6, "chin"), (9, "table"), (14.7, "hip"), (16.2, "rest"), (22, "chest"), (25, "rest"), (27.5, "table"), (32.8, "table"), (55, "clap"), (56.0, "chest"), (57.4, "clap"), (59, "table"), (77.9, "wave", 0.25), (78.8, "out", 0.35), (79.4, "open"), (83.2, "table"),
       (86.9, "face"), (90.2, "chin"), (98.2, "table"), (99.7, "up"), (101.6, "chest"), (117, "chest"), (123.4, "table"), (133.2, "rest"), (136, "hair"), (138.2, "rest")],
    shut=[(52.05, 52.75), (53.1, 53.8), (117.4, 118.6)],
    face=[(0, "smile"), (14.6, "smile"), (50, "neutral"), (54.6, "laugh"), (58.6, "smile"), (77.6, "surprised"), (79.7, "smile"), (83.3, "surprised"), (85, "smile"), (86.7, "laugh"), (89.6, "smile"),
          (99.3, "surprised"), (102.2, "smile"), (114.2, "surprised"), (117.0, "neutral"), (123, "blush"), (126, "neutral"), (130, "sad"), (133.2, "neutral"), (138.8, "smile")])

# ================= evening, scene 8 =================
ryu8 = Actor(kit.ryu, "ryu", pos=[(0, RC)], sit=[(0, 1.0)], yaw=[(0, RY)],
    turn=[(0, 0), (229.8, -0.4), (231.2, 0.1), (233.2, 0.2), (234.6, 0), (240.6, -0.3), (243, 0.05)],
    nod=[(0, 0), (229.6, -0.25), (233, 0.05), (240.6, 0.2), (243, 0), (249.8, 0.1), (253.2, 0)],
    lean=[(0, 0), (230.6, 0.15), (233.2, 0.3), (235.8, -0.1), (237.4, 0), (242.8, 0.3, 0.8), (253, 0.27)],
    L=[(0, "table"), (229.6, "chin"), (231, "head"), (233.4, "table"), (236.2, "out"), (238, "table"), (240.4, "chest"), (243, V(-0.18, TOP + 0.1, 0.42))],
    R=[(0, "table"), (231, "head"), (233.4, "table"), (236.2, "out"), (238, "table"), (243, V(-0.1, TOP + 0.12, 0.3)), (252.8, lambda t: V(-0.05, TOP + 0.16, 0.35))],
    face=[(0, "smile"), (230.4, "determined"), (233.2, "neutral"), (235.9, "surprised"), (237.8, "smile"), (240.4, "sad"), (243, "smile"), (249, "blush"), (252.8, "smile")],
    shut=[(249.6, 250.4), (254.6, 255.6)])
lily8 = Actor(kit.lily, "lily", pos=[(0, LC)], sit=[(0, 1.0)], yaw=[(0, LY)],
    turn=[(0, 0), (229.5, 0.3), (232, -0.1), (234.8, 0.25), (237, 0), (247, -0.15), (253, 0)],
    nod=[(0, 0), (229, 0.15), (231.6, -0.08), (234, 0.1), (240, 0), (247.2, 0.1), (252.8, 0)],
    lean=[(0, 0), (242.8, 0.3, 0.8), (247.0, 0.52, 0.9), (252.4, 0.3, 0.8)], bank=[(0, 0), (236.2, 0.12), (239, 0), (247.0, 0.1), (252.6, 0)],
    bounce=[(0, 0), (236.4, 0.7), (238, 0)],
    L=[(0, "cup"), (230.8, "sip"), (232.6, "cup"), (235.4, "table"), (243.1, V(0.0, TOP + 0.13, 0.38))],
    R=[(0, "cup"), (230.8, "sip"), (232.6, "cup"), (235.4, "chin"), (240, "hair"), (242.4, "table"), (247.2, "face", 0.7), (252.4, V(0.12, TOP + 0.1, 0.44))],
    talk=[(249.0, 252.7)],
    shut=[(231, 232.3), (253.6, 255)],
    face=[(0, "smile"), (236.2, "laugh"), (238.2, "smile")])

# background life
barista_ = Actor(kit.barista, "barista", pos=[(0, V(5.6, 0, -3.75))],
    move=[(9, 11, V(3.9, 0, -3.75)), (26, 28.5, V(6.9, 0, -3.75)), (84, 87, V(4.3, 0, -3.75)), (232, 235, V(6.6, 0, -3.75))],
    yaw=[(0, 0), (9, -1.4), (11, 0), (26, 1.4), (28.5, 0), (84, -1.4), (87, 0), (114.4, -1.0), (122, 0), (232, 1.4), (235, 0)],
    L=[(0, "cup")], R=[(0, lambda t: barista_.state(t)["p"] + V(0.18 + 0.1 * sin(t * 6), 2.0, 0.72 + 0.06 * cos(t * 6)))], face=[(0, "smile"), (114.4, "surprised"), (122, "smile")])
g1 = Actor(kit.guest1, "guest1", pos=[(0, V(-7.0, 0, -2.8))], sit=[(0, 1.0)], yaw=[(0, 1.2), (114.5, 0.9), (122, 1.2)],
    turn=[(0, 0.1), (6, -0.3), (12, 0.2), (36, -0.2), (77.4, 0.2), (114.5, 0.1), (122, 0)], L=[(0, "table"), (8, "open"), (10, "table"), (56, "chin")], R=[(0, "table"), (30, "sip"), (32, "table"), (79, "up"), (81, "table")],
    face=[(0, "smile"), (77.4, "surprised"), (82, "smile"), (114.5, "surprised"), (122, "smile")])
g2 = Actor(kit.guest2, "guest2", pos=[(0, V(-4.4, 0, -2.8))], sit=[(0, 1.0)], yaw=[(0, -1.2), (114.7, 0.75), (122, -1.2)],
    turn=[(0, 0), (9, 0.3), (15, -0.1), (114.7, 0.3), (122, 0)], L=[(0, "table"), (14, "sip"), (16, "table")], R=[(0, "table"), (3, "open"), (5, "table"), (60, "out"), (72, "table")],
    face=[(0, "smile"), (77.6, "surprised"), (82, "smile"), (114.7, "surprised"), (122, "smile")])

w1 = Actor(kit.walker1, "walker1", pos=[(0, V(2, 0, -8.2))], move=[(1, 17, V(-12, 0, -8.2)), (71, 72, V(3, 0, -8.2)), (74, 92, V(-12, 0, -8.2)), (229, 230, V(-12, 0, -8.0)), (231, 248, V(3, 0, -8.0))],
    yaw=[(0, -pi / 2), (229, pi / 2)], face=[(0, "smile")])
w2 = Actor(kit.walker2, "walker2", pos=[(0, V(-13, 0, -9.2))], move=[(24, 42, V(3, 0, -9.2)), (50, 51, V(3, 0, -9.0)), (52, 60, V(-4, 0, -9.0)), (98, 112, V(-13, 0, -9.0)), (115, 134, V(3, 0, -9.2)), (236, 254, V(-12, 0, -9.0))],
    yaw=[(0, pi / 2), (50, -pi / 2), (113, pi / 2), (235, -pi / 2)], face=[(0, "smile")])
CAT = V(-2.95, 0.03, 1.15)

# ================= void =================
ryuV = Actor(kit.ryu, "ryu", pos=[(0, V(VX, 0, 0))], yaw=[(0, 0.2), (60, 0.0)],
    turn=[(0, 0), (45.6, -0.6), (46.8, 0.6), (48.2, 0)], nod=[(0, 0), (47.4, 0.15), (60, -0.35)], shake=[(0, 0.1), (47.5, 0.25), (49.7, 0)],
    lean=[(0, 0), (47.4, 0.15)], L=[(0, "head"), (60, "head")], R=[(0, "head"), (60, "head")],
    face=[(0, "surprised"), (47.4, "squint"), (59, "surprised")])
lilyV = Actor(kit.lily, "lily", pos=[(0, V(VX, 0, 0))], yaw=[(0, 0)], turn=[(0, 0), (62, 0.2), (65, -0.2), (67.6, 0)], nod=[(0, 0.22)],
    lean=[(0, 0.1)], bank=[(0, 0), (63, 0.1), (66.5, -0.1)], L=[(0, "chin")], R=[(0, "chin"), (67.2, "hair")], face=[(0, "smile"), (67.2, "laugh")])

# ================= flashback =================
ryuF = Actor(kit.ryu, "ryu", pos=[(0, S + V(-6.0, 0, -1.2))], yaw=[(0, 0.5), (109, 0.95), (111, 1.35)], turn=[(0, -0.5), (108.4, 0.2), (110, 0.4), (112.6, 0)],
    nod=[(0, 0.2), (108.2, 0), (112.4, 0.3)], lean=[(0, 0), (110.6, 0.12), (112.4, 0.15)], L=[(0, "rest"), (109.0, "chest"), (110.6, "wave"), (111.7, "rest", 0.8)], R=[(0, "rest"), (109.0, "chest"), (112, "rest", 0.8)],
    face=[(0, "neutral"), (108.2, "surprised"), (109.4, "blush"), (112.2, "sad")])
lilyF = Actor(kit.lily, "lily", pos=[(0, S + V(-9.6, 0, 0.6))], move=[(106.6, 114.6, S + V(0.6, 0, 0.6))], yaw=[(0, pi / 2)], turn=[(0, 0), (109.2, 0.5), (110.8, -0.1)],
    L=[(0, "rest")], R=[(0, "rest"), (108.6, "hair"), (109.8, "rest")], face=[(0, "smile")])

# ================= street, scenes 5-7 =================
W0, W1 = 144.0, 187.6                       # they walk hand in hand from W0, she stops at W1
WX = -30.0


def dist(t):
    v = 0.92
    return v * (min(max(t, W0), W1) - W0)


def off(t):                                  # she skips ahead, spins, waits for him
    return kf([(0, 0.0), (155.0, 1.7, 1.8), (161.6, 0.0, 2.4)], t)


ZR, ZL = 0.72, -0.72
XE = WX + dist(W1)                           # where they stop
CX = lambda t: SX + WX + dist(t)


def joined(t):
    return V(CX(t) + 0.12 + 0.5 * off(t), 1.34 + 0.05 * sin(t * 4.6), (ZR + ZL) / 2 + 0.02)


B0, B1 = S + V(XE, 0, ZR), S + V(XE, 0, ZL)
AWAY = B1 + V(2.6, 0, 0.1)
NEAR = B0 + V(1.6, 0, 0.0)
FALL = 221.6
ryu5 = Actor(kit.ryu, "ryu", pos=[(0, B0)], dist=(W0, W1 + 0.05, dist, S + V(WX, 0, ZR)),
    yaw=[(0, pi / 2), (166.3, 1.15), (174, pi / 2), (187.8, 1.75), (189.6, 1.35), (218.2, 0.95), (220.7, 1.35)],
    turn=[(0, 0), (146, 0.35), (149, -0.2), (152, 0.5), (155.4, 0.1), (166.0, 0.5), (170.2, 0.1), (172, 0.5), (174.4, -0.5), (177, 0.4), (179.6, -0.3), (184.6, -0.6), (187.6, 0.4), (190, 0), (195, 0), (202.8, 0), (224, 0)],
    nod=[(0, 0), (150, 0.12), (153, 0), (164.5, -0.05), (169.4, 0.15), (171, -0.05), (174.6, 0.15), (184.5, 0.35), (187.6, 0.05), (194.6, 0.42), (200.9, -0.05), (218, 0)],
    lean=[(0, 0), (177, 0.12), (184.5, 0.18), (188, 0), (192.6, 0.18), (194.6, 0.12), (201, -0.1), (204, 0), (216.6, -0.08), (218.2, 0)],
    shake=[(0, 0), (175.5, 0.12), (178, 0), (180, 0.1), (183, 0)],
    L=[(0, "rest"), (155.6, "chest"), (158.4, "rest"), (170, "chest"), (173, "rest"), (175.4, "head"), (178.6, "chest"), (184.6, "rest"), (194.8, "chest"), (201, "chest"), (205, "rest"), (216.4, "out", 0.2), (219, "rest", 0.8)],
    R=[(0, joined), (155.0, "reach"), (157.6, "chest"), (161.4, "reach"), (163.6, joined), (192.6, "reach", 0.7), (195.4, "rest", 1.2), (201, "chest"), (205, "rest"), (216.4, "out", 0.2), (219, "rest", 0.8)],
    talk=[(170.0, 171.3)],
    face=[(0, "blush"), (147.6, "smile"), (155, "blush"), (160, "smile"), (166, "blush"), (174.2, "surprised"), (177.4, "sad"), (187.5, "surprised"), (192, "sad"), (200.9, "surprised"), (205.6, "blush"), (216.3, "surprised"), (218.3, "blank"), (224.9, "blank")])
lily5 = Actor(kit.lily, "lily", pos=[(0, B1)], dist=(W0, W1 + 0.05, lambda t: dist(t) + off(t), S + V(WX, 0, ZL)),
    move=[(193.4, 196.4, AWAY), (205.0, 206.6, NEAR), (225.2, 226.4, NEAR + V(-0.35, 0, 0.5))],
    yaw=[(0, pi / 2), (155.2, pi / 2 + 2 * pi, 1.9), (157.2, 2 * pi + 0.7), (161.4, 2 * pi + pi / 2), (166.0, 2 * pi + 0.95), (174, 2 * pi + pi / 2), (188.6, 2 * pi + 0.9), (192.6, 2 * pi + pi / 2, 0.8), (200.8, 2 * pi - 1.35, 0.8)],
    turn=[(0, 0), (145.4, -0.4), (148.2, 0.1), (151, -0.35), (154, 0), (166, -0.35), (170, 0), (180, 0.2), (188.8, 0), (201, 0), (208, 0.12), (211, -0.1), (224.8, 0)],
    nod=[(0, 0), (145.5, -0.3), (148, 0), (158, 0.1), (166.0, -0.05), (189, 0.05), (195, 0.15), (201, 0), (216, 0.05), (224.8, -0.1), (226, 0.3)],
    lean=[(0, 0), (155.4, -0.06), (157.6, 0), (202.8, 0.12), (205, 0.02), (215.8, 0.3), (218.4, 0.04), (221.9, 0.3), (224.6, -0.06), (226, 0.3)],
    bank=[(0, 0), (155.4, 0.1), (157.4, 0), (166, 0.08), (170, 0), (216, 0.1), (219.4, -0.14), (221.6, 0)],
    bounce=[(0, 0), (224.7, 1.0), (227.9, 0.6)],
    jump=[(155.2, 155.9, 0.3), (156.0, 156.7, 0.3), (224.8, 225.2, 0.12)],
    L=[(0, joined), (155.0, "out", 0.3), (157.6, "rest"), (161.8, "back"), (163.6, joined), (192.4, "rest", 0.8), (195.8, "chest"), (202.7, "open"), (205.2, "chest"), (208.6, "open"), (210, "chest"), (211.6, "hair"), (213.7, "chest"), (215.9, lambda t: ryu5.head(t) + V(0.24, -0.2, 0.5), 0.5), (218.2, "chest"), (222, "face", 0.2), (224.7, "belly")],
    R=[(0, "rest"), (145.2, "offer"), (148.4, "rest"), (155.0, "out", 0.3), (157.7, "hair"), (160.0, "rest"), (170.4, "chest"), (173, "rest"), (188.8, "chest"), (195.8, "chest"), (202.7, "open"), (205.2, "rest"), (207.4, "open"), (209.4, "chest"), (212, "open"), (214.8, "chest"), (219.6, "wave"), (221.7, "face", 0.2), (224.7, "belly")],
    shut=[(189.4, 190.4), (196.4, 199.8), (209.8, 210.7)],
    face=[(0, "smile"), (155.0, "laugh"), (157.8, "smile"), (165.8, "smile"), (170, "blush"), (174, "smile"), (180, "neutral"), (187.6, "surprised"), (189.4, "neutral"), (193.4, "sad"), (200.9, "smile"), (205.4, "smile"), (208.2, "blush"), (211.4, "smile"), (218.3, "smile"), (221.7, "surprised"), (224.6, "laugh")])


def actor(name, t):
    w = where(t)
    if w == "cafe":
        a = (ryu8, lily8) if t > 200 else (ryu1, lily1)
    else:
        a = dict(void=(ryuV, lilyV), flash=(ryuF, lilyF), street=(ryu5, lily5))[w]
    return a[name == "lily"]


def head_pos(name, t):
    return actor(name, t).head(t)


# ================= per-frame drawing =================
RNG = np.random.default_rng(5)
RAIN = RNG.uniform(0, 1, (26, 5))


def thought_orb(m, p, t, s=0.3):
    heart(m, p, s * (1 + 0.08 * sin(t * 9)), rot(0.5 * sin(t * 2)))
    a = np.arange(7) * 0.9 + t * 3
    m.air.emit(np.stack((p[0] + 0.5 * np.cos(a), p[1] + 0.35 * np.sin(a * 1.3), p[2] + 0.4 * np.sin(a)), 1), 0.03, 0.8, 0, 0.5)


def draw_cafe(m, t):
    late = t > 200
    R, L = (ryu8, lily8) if late else (ryu1, lily1)
    R.draw(m, t); L.draw(m, t)
    for a in (barista_, g1, g2):
        a.draw(m, t)
    for a in (w1, w2):                                   # people passing outside the window
        x = a.base(t)[0][0]
        if -11.5 < x < 2.6:
            a.draw(m, t)
    eat = ease(80.6, 81.2, t) * (1 - ease(97.75, 97.95, t))
    look = kf([(0, 0.25), (14.6, 0.75), (21, -0.1), (33.3, 0.5), (50, 0), (76.8, 0.4), (79.5, 0.05), (97.7, 0.7, 0.2), (102.5, 0.9), (104, 0.1), (114.4, 0.45), (122, 0), (133.4, 0.8), (142, 0.5), (230.4, 0.4), (236, 0), (252.8, 0.5)], t, 0.35)
    alert = max(ease(33.3, 33.5, t) * (1 - ease(37, 38, t)), ease(76.8, 77, t) * (1 - ease(79.5, 80, t)), ease(98.8, 99, t) * (1 - ease(103, 104, t)), ease(114.4, 114.6, t) * (1 - ease(121, 122, t)))
    kit.cat(m, CAT, 0.75, t, look, eat, alert)
    if 78.6 < t < 98.4:                                    # one slice lands right in front of him
        slice_(m, CAT + rot(0.75) @ V(0, max(0.05, 7 - 11 * (t - 78.6)), 0.52), 0.55 * (1 - 0.35 * ease(81.5, 97.5, t)), rot(0.75 + pi))
    kit.clock(m, V(0.62, 4.55, -5.4), 15.2 + t / 3600 * 8 if not late else 20.4 + (t - 228) / 3600)
    # mugs follow the hands that hold them
    held = (4.4 <= t < 8.6)
    p = (ryu1.hand(0, t) + ryu1.hand(1, t)) / 2 - V(0, 0.14, 0) if held else CUP_R
    if held:
        p = lerp(CUP_R, p, min(ease(4.4, 4.9, t), 1 - ease(8.1, 8.6, t)))
    mug(m, p, 7, steam=t if t < 40 or late else None)
    if late or t >= 27:
        q = CUP_L
        if late and t < 235.4:
            q = lerp((lily8.hand(0, t) + lily8.hand(1, t)) / 2 - V(0, 0.14, 0), CUP_L, ease(234.9, 235.4, t))
        mug(m, q, 14, steam=t)
    mug(m, V(-5.4, TOP, -2.4), 1); mug(m, V(-6.0, TOP, -2.4), 3)
    if 76.4 < t < 90:                                   # it is literally raining pizza
        for j, (a, b, c, d, e) in enumerate(RAIN):
            t0 = 76.6 + 3.6 * a
            x, z = -4.6 + 9.2 * b, -3.6 + 4.6 * c
            if abs(x) < 2.2 and z > -1.2:
                z = -1.6 - d
            y = max(0.09, 8 - 9.5 * max(0, t - t0) ** 1.25)
            if t > t0:
                spin = (t - t0) * (3 + 5 * d) if y > 0.1 else 0
                s = 0.6 + 0.35 * e
                s *= 1 - ease(88.4, 89.8, t)
                if s > 0.02:
                    slice_(m, V(x, y, z), s, rot(a * 6 + spin * 0.6) @ tilt(spin))
        g = lily1.hand(1, t)
        if 78.0 < t < 86.4:
            slice_(m, g + V(0, 0.16, 0.05), 0.62 * (1 - ease(86, 86.4, t)), rot(LY + 0.3) @ tilt(1.2))
        s = 0.9 * (1 - ease(88.4, 89.8, t))
        if t > 77.2 and s > 0.02:
            slice_(m, V(0.02, max(TOP + 0.05, 8 - 12 * (t - 77.2)), -0.2), s, rot(0.5))
    if 85.5 < t < 90.1:                                  # rule board
        h = (ryu1.hand(0, t) + ryu1.hand(1, t)) / 2
        k = ease(85.5, 85.9, t) * (1 - ease(89.65, 90.05, t))
        A = rot(0.35) @ roll(0.05 * sin(t * 5))
        m.box(h + A @ V(0, 0.42, 0.03), V(1.9, 0.86, 0.06) * k, 104, 0, A)
        m.box(h + A @ V(0, 0.42, 0.075), V(1.78, 0.72, 0.03) * k, 50, 0, A)
    if 94.7 < t < 98.2:                                  # brain overheating
        hd = ryu1.head(t)
        for d in (-1, 1):
            m.air.smoke(hd + V(0.5 * d, 0.1, 0), t + d, 0.35)
    if 98.6 < t < 102.6:                                 # the real thought escapes, he fails to catch it
        a, b = ryu1.head(98.6) + V(0, 0.75, 0.1), lily1.head(102.5) + V(-0.1, -0.7, 0.45)
        u = ease(98.9, 102.4, t)
        thought_orb(m, lerp(a, b, u) + V(0, 0.75 * sin(pi * u) + 0.12 * sin(t * 6), 0.35 * sin(pi * u)), t, 0.3 * ease(98.6, 99, t) * (1 - ease(102.3, 102.6, t)))
    if 230 < t < 236:                                    # embarrassing thoughts, on purpose - and nothing happens
        hd = ryu8.head(t)
        for j in range(7):
            t0 = 230.6 + j * 0.42
            u = (t - t0) / 2.6
            if 0 < u < 1:
                p = hd + V(-0.7 + 0.28 * j + 0.2 * sin(t * 2 + j), 0.6 + 1.9 * u, 0.1)
                s = 0.36 * min(1, u * 6) * (1 - ease(0.75, 1, u))
                if s > 0.01:
                    (slice_(m, p, s * 1.7, tilt(1.3) @ rot(t + j)) if j % 2 else heart(m, p, s, rot(0.5 * sin(t + j))))
    if t > 252.8:
        for j in range(9):
            u = ((t - 252.8) * 0.33 + j / 9) % 1
            s = 0.13 * min(1, u * 5) * (1 - ease(0.7, 1, u)) * ease(252.8, 253.6, t)
            if s > 0.01:
                heart(m, V(0.9 * sin(j * 2.2) * (0.3 + u), TOP + 0.4 + 2.6 * u, 0.2 + 0.5 * cos(j * 1.7)), s, rot(t + j))


def draw_void(m, t):
    if t < 50:
        ryuV.draw(m, t)
        for j in range(6):
            a = j * pi / 3 + 0.5
            kit.alarm(m, V(VX + 4.6 * sin(a), 0, 4.6 * cos(a) - 1.0), t)
        for j in range(5):                               # thoughts bouncing around his skull
            a = t * 1.7 + j * 1.257
            heart(m, V(VX + 2.3 * cos(a), 2.6 + 0.8 * sin(t * 3 + j), 1.7 * sin(a) - 0.6), 0.22, rot(a))
        return
    # a giant Lily leans over the tiny you, reading everything
    with warp(m, V(VX, 0, 0), 7.0, to=V(VX, -9.4, -6.5)):
        lilyV.draw(m, t)
    u = t - 59.9
    x = 2.7 * sin(u * 1.15)
    yaw = pi / 2 if cos(u * 1.15) > 0 else -pi / 2
    yaw = 1.35 * np.tanh(3 * cos(u * 1.15))
    run = Actor(kit.ryu, "ryu", pos=[(0, V(VX + x, 0, 1.6))], yaw=[(0, yaw)], nod=[(0, -0.1)], lean=[(0, 0.12)], L=[(0, "up")], R=[(0, "up")], face=[(0, "surprised")])
    w = u * 1.15
    n = np.floor((w + pi / 2) / pi)
    c = 2.7 * (2 * n + (-1) ** n * sin(w)) / 0.42          # step phase follows the distance run
    run.k["bob"] = [(0, 0.09 * abs(sin(c)))]
    st = run.state(t)
    A = rot(yaw)
    from engine.characters import pose
    feet = [(st["p"] + A @ V(0.17 * d, max(0, -0.36 * sin(c + (d > 0) * pi)), 0.42 * cos(c + (d > 0) * pi)), None) for d in (-1, 1)]
    hands = [st["p"] + A @ V(0.55 * d, 3.05 + 0.25 * sin(t * 15 + d), 0.2) for d in (-1, 1)]
    pose(m, t, kit.ryu, st["p"], yaw, turn=0.3 * sin(t * 3), nod=-0.12, lean=0.14, bob=0.1 * abs(sin(c)), feet=feet, hands=hands, id="ryu", expression="surprised")
    for j in range(12):                                  # his thoughts fly up to her
        v = ((t - 60) * 0.32 + j / 12) % 1
        s = 0.2 * min(1, v * 5) * (1 - ease(0.8, 1, v))
        if s > 0.01:
            p = lerp(V(VX + x, 3.3, 1.6), V(VX + 3 * sin(j * 2.1), 10.0, -3.0), v) + V(0.5 * sin(v * 7 + j), 0, 0)
            (slice_(m, p, s * 2, tilt(1.2) @ rot(t + j)) if j % 4 == 0 else heart(m, p, s, rot(t * 2 + j)))


def draw_flash(m, t):
    ryuF.draw(m, t); lilyF.draw(m, t)
    if t > 109.2:
        for j in range(4):
            u = (t - 109.2 - j * 0.35) / 2.2
            if 0 < u < 1:
                heart(m, ryuF.head(t) + V(0.3 * sin(j * 2 + t), 0.6 + 1.2 * u, 0), 0.17 * min(1, u * 5) * (1 - ease(0.7, 1, u)) + 1e-3, rot(t + j))
    m.air.snow(m.eye, t, 700, 18)


def draw_street(m, t):
    lily5.draw(m, t)
    if t < FALL - 0.4:
        ryu5.draw(m, t)
    else:                                                # total system failure: he tips over like a plank
        x = max(0.0, t - FALL)
        a = min(1.45, 0.9 * x * x * 2.2)
        if a >= 1.45:
            y = x - 0.856
            a = 1.45 - 0.09 * abs(sin(y * 9)) * np.exp(-4 * y)
        p = ryu5.state(t)["p"]
        yw = ryu5.state(t)["yaw"]
        with warp(m, p, 1.0, rot(yw) @ tilt(-a) @ rot(-yw), to=p + V(0, 0.3 * sat(a), 0)):
            ryu5.draw(m, t)
        land = p + rot(yw) @ V(0, 0.2, -1.9)
        m.air.powder(land, (t - FALL - 0.86) / 1.3, 1.7)
    if 150.3 < t < 154.9 or 162 < t < 173.8:             # the quiet parts drift over to her
        for j in range(5):
            u = ((t - 150.3) * 0.42 + j / 5) % 1
            a, b = ryu5.head(t) + V(0, 0.65, 0), lily5.head(t) + V(0, 0.45, 0)
            s = 0.17 * min(1, u * 5) * (1 - ease(0.8, 1, u))
            if s > 0.01:
                heart(m, lerp(a, b, u) + V(0.1 * sin(j * 3), 0.65 * sin(pi * u), 0), s, rot(t * 2 + j))
    if 174.6 < t < 188.3:                                # the old voice, the loud one
        k = ease(174.6, 177.6, t) * (1 - ease(187.0, 188.3, t))
        low = 3.7 if 179.9 <= t < 184.7 else 0.0            # it bends down to his ear
        c = V(CX(t) - 1.6, 0, -1.9)
        fearA = Actor(kit.fear, "fear", pos=[(0, c)], yaw=[(0, 0.65)], turn=[(0, 0.2)], nod=[(0, 0.3)], lean=[(0, 0.32)],
                      L=[(0, "claw")], R=[(0, "claw")], face=[(0, "determined")], talk=[(177.5, 187.0)])
        for j in range(3):                                  # it bursts out of the snow
            m.air.powder(c + V(1.1 * (j - 1), 0.1, 0.3), (t - 174.75 - 0.35 * j) / 1.7, 2.6)
        for j in range(22):
            u = t - 174.8 - 0.05 * (j % 9)
            a = j * 2.4
            y = 0.1 + (3.2 + 1.6 * sin(j * 3.1)) * u - 4.2 * u * u
            if u > 0:
                g = 1.0 + 1.7 * min(u, 1.15)
                z = 0.13 + 0.1 * (j % 4)
                slab(m, j, c + V(g * cos(a), max(0.05, y), g * sin(a) * 0.8), V(z, z * 0.6, z), rot(a + 3 * min(u, 1.1)) @ tilt(4 * min(u, 1.1)))
        m.air.smoke(c + V(-1.2, 0.2, 0.4), t, 1.5 * k); m.air.smoke(c + V(1.2, 0.2, 0.2), t + 0.7, 1.5 * k)
        with warp(m, c, 2.5, to=c + V(0, -8.5 * (1 - k) - low, 0)):
            hd, HH = fearA.draw(m, t)
            for d in (-1, 1):
                m.ball(hd + HH @ V(0.15 * d, -0.01, 0.47), (0.07, 0.045, 0.03), 72, 0, HH @ roll(0.45 * d), n=11, m=8)
    m.air.snow(m.eye, t, 900 if 174 < t < 201 else 620, 18)
    for a in (ryu5, lily5):                              # breath in the cold
        if t < 218 and np.linalg.norm(a.head(t) - m.eye) > 4.2 and int(t * 0.6 + a.phase) % 2 == 0:
            m.air.breath(a.head(t), rot(a.state(t)["yaw"]), t)


def animate(m, t):
    # clamp shutter samples to the current shot so a cut never shows the wrong set
    a, b = SPAN[m.shot]
    t = min(max(t, a), b - 0.002)
    dict(cafe=draw_cafe, void=draw_void, flash=draw_flash, street=draw_street)[where(t)](m, t)


def world(m):
    kit.cafe(m); kit.street(m); kit.void(m)


# ================= cameras =================
SHOTS, SPAN = [], {}


def shot(name, t0, t1, keys, light="cafe", size=13, sd=0.3, center=None):
    """keys: (u in 0..1 or absolute time, eye, aim, fov)."""
    ks = []
    for k in keys:
        t = t0 + (t1 - t0) * k[0] if k[0] <= 1 else k[0]
        ks.append((t, tuple(k[1]), tuple(k[2]), *k[3:]))
    c = center if center is not None else (ks[0][2][0], 0, ks[0][2][2])
    SHOTS.append(Shot(name, t0, ks, light=light, shadow=(tuple(c), size), sd=sd))
    SPAN[name] = (t0, t1)


O = (0, 0, 0)
f = 34
rh = lambda t: ryu1.head(t)
lh = lambda t: lily1.head(t)


def cu(a, t0, t1, eye0, eye1, d0=(0, -0.12, 0), d1=None, fov0=30, fov1=None):
    """Close-up on an actor: eye given relative to the head."""
    p, q = a.head(t0 + 0.02), a.head(t1 - 0.02)
    d1 = d0 if d1 is None else d1
    return [(0, p + V(*eye0), p + V(*d0), fov0), (1, p * 0.4 + q * 0.6 + V(*eye1), p * 0.4 + q * 0.6 + V(*d1), fov1 or fov0)]


C = dict(center=(0, 0, -0.5), size=12)
# --- 1. the cafe
shot("open", 0, 4.3, [(0, (-1.0, 4.6, 12.5), (0.2, 2.6, -2), 38), (1, (-2.2, 2.9, 7.2), (-0.7, 1.9, -0.6), 36)], **C)
shot("cocoa", 4.3, 7.3, cu(ryu1, 4.3, 7.3, (2.0, 0.2, 3.6), (1.7, 0.05, 3.1), (0.25, -0.45, 0), fov0=33), **C)
shot("her", 7.3, 12.3, [(0, (-3.4, 2.7, 2.3), (4.4, 1.9, -1.8), 36), (1, (-2.2, 2.6, 1.7), (4.8, 2.1, -1.7), 24)], **C)
shot("shy", 12.3, 14.6, cu(ryu1, 12.3, 14.6, (1.9, 0.1, 3.4), (1.7, 0.0, 3.0), (0.1, -0.2, 0)), **C)
shot("looksup", 14.6, 16.5, [(0, (2.6, 2.6, 1.8), (4.8, 2.35, -1.6), 34), (1, (2.9, 2.6, 1.4), (4.8, 2.4, -1.55), 30)], **C)
shot("walkover", 16.5, 21.0, [(0, (-2.4, 2.4, 6.2), (3.6, 1.8, -0.8), 38), (0.7, (-0.6, 2.4, 6.8), (1.0, 1.8, 0), 38), (1, (0, 2.4, 6.8), (0.1, 1.8, 0), 37)], **C)
shot("stupid", 21.0, 24.8, cu(ryu1, 21.0, 24.8, (1.6, 0.05, 3.1), (1.3, 0.0, 2.5), (0.05, -0.2, 0)), **C)
shot("openmouth", 24.8, 29.2, [(0, (-0.6, 2.5, 5.6), (0, 2.0, 0), 34), (1, (0.5, 2.4, 5.0), (0, 2.0, 0), 33)], **C)
shot("answer", 29.2, 33.2, cu(lily1, 29.2, 33.2, (-1.7, 0.1, 3.0), (-1.5, 0.05, 2.5), (0, -0.2, 0)), **C)
shot("freeze", 33.2, 36.0, cu(ryu1, 33.2, 36.0, (1.7, 0.1, 3.0), (1.2, 0.0, 2.0), (0, -0.1, 0), fov0=32), **C)
shot("onlythought", 36.0, 40.0, [(0, (0.4, 2.7, 5.6), (-0.1, 2.0, 0), 34), (1, (-0.8, 2.5, 5.2), (0, 2.0, 0), 32)], **C)
# --- 2. inside his head
shot("quiet", 40.0, 45.2, cu(ryu1, 40.0, 45.2, (1.5, 0.1, 2.9), (1.0, 0.05, 1.9), (0, -0.05, 0)), **C)
shot("alarms", 45.2, 49.7, [(0, (VX - 4.6, 3.4, 8.6), (VX, 1.9, -0.4), 40), (1, (VX + 2.4, 2.6, 5.4), (VX, 2.3, 0), 38)], light="alpine", center=(VX, 0, 0), size=12)
shot("blinkcu", 49.7, 51.9, cu(ryu1, 49.7, 51.9, (1.4, 0.05, 2.5), (1.2, 0.0, 1.9), (0, -0.05, 0)), **C)
shot("blinks", 51.9, 54.5, cu(lily1, 51.9, 54.5, (-1.3, 0.05, 2.3), (-1.15, 0.0, 1.9), (0, -0.05, 0)), **C)
shot("toy", 54.5, 59.9, [(0, (-1.6, 2.4, 4.4), (0.7, 1.95, -0.1), 34), (1, (-0.4, 2.4, 5.4), (0.2, 1.95, -0.1), 35)], **C)
shot("giant", 59.9, 65.0, [(0, (VX - 1.0, 1.5, 11.0), (VX, 5.2, -2), 54), (1, (VX + 1.5, 1.1, 13.0), (VX, 5.4, -3), 52)], light="alpine", center=(VX, 0, 0), size=14)
shot("giant2", 65.0, 70.77, [(0, (VX + 5.0, 2.6, 11.0), (VX, 5.0, -3), 54), (1, (VX - 2.0, 1.2, 14.0), (VX, 5.4, -3), 51)], light="alpine", center=(VX, 0, 0), size=14)
# --- 3. panic
shot("logical", 70.77, 73.9, [(0, (0.6, 2.5, 5.6), (0, 2.0, 0), 35), (1, (0.0, 2.4, 5.2), (0, 2.0, 0), 34)], **C)
shot("panic", 73.9, 76.6, cu(ryu1, 73.9, 76.6, (1.5, 0.1, 3.0), (1.2, 0.0, 2.3), (0, -0.05, 0), fov0=33), **C)
shot("pizza", 76.6, 80.0, [(0, (0.6, 2.0, 8.4), (0, 2.6, -1), 40), (1, (-0.4, 2.3, 7.0), (0, 2.1, -0.6), 38)], **C)
shot("hungry", 80.0, 82.7, cu(lily1, 80.0, 82.7, (-1.6, 0.05, 3.2), (-1.4, 0.0, 2.8), (0.05, -0.2, 0), fov0=33), **C)
shot("sink", 82.7, 85.4, [(0, (0.0, 1.9, 5.2), (-0.6, 1.8, 0), 35), (1, (0.1, 1.5, 4.7), (-0.6, 1.4, 0), 35)], **C)
shot("rule", 85.4, 90.1, [(0, (-0.2, 2.7, 6.2), (-0.5, 2.65, 0), 39), (1, (0.4, 2.6, 6.8), (-0.1, 2.6, 0), 39)], **C)
shot("teninches", 90.1, 94.6, [(0, (0.2, 2.35, 4.8), (0, 2.1, 0), 32), (1, (0.0, 2.3, 3.7), (-0.05, 2.15, 0), 32)], **C)
shot("overheat", 94.6, 97.0, cu(ryu1, 94.6, 97.0, (1.5, 0.15, 3.2), (1.2, 0.1, 2.9), (0, 0.1, 0), fov0=34), **C)
shot("catcut", 97.0, 98.4, [(0, CAT + V(1.5, 0.75, 2.2), CAT + V(0.15, 0.36, 0.2), 32), (1, CAT + V(1.35, 0.65, 1.95), CAT + V(0.15, 0.38, 0.2), 30)], **C)
# --- 4. the real one
shot("slips", 98.4, 103.0, [(0, (-0.8, 2.7, 6.0), (-0.4, 2.5, 0), 38), (1, (0.7, 2.6, 5.6), (0.3, 2.35, 0), 37)], **C)
shot("buried", 103.0, 107.0, cu(ryu1, 103.0, 107.0, (1.5, 0.05, 2.7), (1.2, 0.0, 2.0), (0, -0.1, 0)), **C)
shot("firstday", 107.0, 111.0, [(0, S + V(-3.6, 2.4, 6.6), S + V(-6.4, 1.9, -0.6), 38), (1, S + V(-2.0, 2.3, 6.0), S + V(-5.2, 1.9, -0.6), 36)], light="dawn", center=S + V(-5, 0, 0), size=13)
shot("firstday2", 111.0, 114.2, cu(ryuF, 111.0, 114.2, (2.9, 0.1, 1.3), (3.9, 0.3, 2.0), (0, -0.2, 0), fov0=33), light="dawn", center=S + V(-5, 0, 0), size=13)
shot("silent", 114.2, 117.1, [(0, (1.6, 3.0, 6.6), (-1.8, 2.0, -1.6), 40), (1, (1.2, 2.8, 5.8), (-1.8, 2.0, -1.6), 38)], **C)
shot("fades", 117.1, 123.5, cu(lily1, 117.1, 123.5, (-1.5, 0.1, 3.0), (-1.2, 0.0, 2.0), (0, -0.15, 0)), **C)
shot("sayagain", 123.5, 125.45, cu(lily1, 123.5, 125.45, (-1.3, 0.05, 2.4), (-1.2, 0.0, 2.1), (0, -0.05, 0)), **C)
shot("novoice", 125.45, 130.3, cu(ryu1, 125.45, 130.3, (1.6, 0.1, 3.4), (1.4, 0.05, 2.9), (0, -0.3, 0), fov0=34), **C)
shot("gives", 130.3, 133.2, [(0, (0.8, 2.6, 5.6), (-0.1, 1.9, 0), 34), (1, (0.4, 2.9, 6.4), (0, 1.9, 0), 35)], **C)
# --- 5. walk with me
shot("stands", 133.2, 139.1, [(0, (-0.8, 2.2, 6.2), (0.4, 2.0, 0), 38), (1, (-1.2, 2.4, 6.6), (0.8, 2.0, 0.2), 38)], **C)
shot("offer", 139.1, 142.4, [(0, (-2.6, 2.7, 4.4), (0.6, 2.1, 0.9), 36), (1, (-2.1, 2.6, 4.2), (0.4, 2.05, 0.9), 33)], **C)
shot("takeit", 142.4, 144.6, [(0, (-0.7, 2.6, 6.2), (-0.4, 2.0, 0.6), 37), (1, (-0.5, 2.6, 5.2), (-0.45, 2.2, 0.8), 36)], **C)


def track(name, t0, t1, e0, e1, a0, a1, f0, f1, light="dusk", who=None):
    n = max(2, int((t1 - t0) / 0.5))
    ks = []
    for i in range(-1, n + 2):
        u = i / n
        t = t0 + (t1 - t0) * u
        x = CX(t) + (off(t) if who == "lily" else 0.5 * off(t))
        v = sat(u)
        ks.append((t, tuple(V(x, 0, 0) + lerp(V(*e0), V(*e1), v)), tuple(V(x, 0, 0) + lerp(V(*a0), V(*a1), v)), lerp(f0, f1, v)))
    SHOTS.append(Shot(name, t0, ks, light=light, shadow=((CX((t0 + t1) / 2), 0, 0), 15), sd=0.3))
    SPAN[name] = (t0, t1)


track("snowstreet", 144.6, 150.0, (10.0, 3.4, 5.5), (6.6, 2.6, 2.6), (0.4, 2.4, -0.5), (0.1, 2.0, 0), 40, 36)
track("quietparts", 150.0, 154.9, (5.2, 2.7, 0.9), (4.7, 2.6, -0.3), (0, 2.6, 0), (0, 2.65, 0), 33, 32)
track("laughs", 154.9, 157.6, (4.8, 2.4, 4.4), (4.6, 2.3, 3.4), (0.4, 2.0, -0.2), (0.4, 2.1, -0.2), 40, 37)
track("tuck", 157.6, 160.2, (1.5, 2.7, 3.2), (1.3, 2.75, 2.7), (0.0, 2.6, -0.42), (0.0, 2.68, -0.42), 30, 27, who="lily")
track("replay", 160.2, 166.1, (-5.6, 3.3, 1.0), (-5.0, 2.7, -0.8), (0.6, 2.1, 0), (0.8, 2.2, 0), 40, 38)
track("really", 166.1, 169.9, (3.2, 2.7, 0.7), (2.9, 2.7, 0.5), (0.0, 2.6, -0.35), (0.0, 2.62, -0.35), 36, 34)
track("everyday", 169.9, 174.1, (3.8, 2.7, 0.9), (5.4, 2.8, 1.5), (0, 2.55, 0.1), (0, 2.3, 0), 34, 37)
# --- 6. the fear
track("fear", 174.1, 179.9, (5.4, 1.6, 3.4), (6.6, 1.2, 4.6), (0, 2.6, 0), (-0.8, 3.9, -0.8), 40, 54, light="night")
track("fear2", 179.9, 184.7, (4.0, 2.5, 1.9), (3.6, 2.4, 1.7), (-0.3, 2.9, 0), (-0.35, 3.0, 0), 42, 43, light="night")
track("doesntfall", 184.7, 187.1, (7.6, 1.6, 3.8), (7.0, 1.5, 4.2), (-0.6, 4.0, -0.6), (-0.6, 4.0, -0.6), 54, 54, light="night")
E = V(SX + XE, 0, 0)
N = dict(light="night", center=E, size=14)
shot("stops", 187.1, 189.8, [(0, E + V(5.6, 2.6, 1.6), E + V(0, 2.2, 0), 36), (1, E + V(4.8, 2.5, 1.0), E + V(0, 2.4, 0), 34)], **N)
shot("unread", 189.8, 192.2, cu(lily5, 189.8, 192.2, (2.5, 0.05, 1.0), (2.1, 0.0, 0.8), (0, -0.05, 0)), **N)
shot("letsgo", 192.2, 194.6, [(0, E + V(3.6, 1.9, 0.5), E + V(0.1, 1.5, 0), 28), (1, E + V(4.4, 1.9, 0.6), E + V(0.1, 1.6, 0), 32)], **N)
shot("coldair", 194.6, 197.6, [(0, E + V(-1.0, 3.4, 8.6), E + V(0.9, 2.4, 0), 42), (1, E + V(0.4, 4.4, 11.4), E + V(1.1, 2.6, 0), 43)], **N)
hb = [(0, 0), (.12, .4), (.3, .1), (.42, .55), (.62, .25), (.74, .8), (1, .7)]
shot("heartbeat", 197.6, 200.8, [(u, ryu5.head(198.5) + V(1.9 - 0.7 * z, 0.05, 2.7 - 1.0 * z), ryu5.head(198.5) + V(0, -0.1, 0), 31) for u, z in hb], sd=0.08, **N)
# --- 7. the answer
D = dict(light="dusk", center=E, size=14)
shot("turnsaround", 200.8, 205.4, [(0, E + V(-1.6, 2.9, 3.6), E + V(1.5, 2.2, -0.2), 36), (1, E + V(0.2, 2.75, 2.0), AWAY + V(0, 2.6, 0), 30)], **D)
shot("closer", 205.4, 209.6, [(0, E + V(1.3, 2.5, 6.8), E + V(1.1, 2.1, 0.5), 38), (1, E + V(1.0, 2.5, 5.6), E + V(0.9, 2.2, 0.6), 34)], **D)
shot("weeks", 209.6, 213.6, cu(lily5, 209.6, 213.6, (-1.5, 0.1, 2.6), (-1.3, 0.05, 2.2), (0, -0.1, 0)), **D)
shot("cutetoo", 213.6, 218.1, [(0, E + V(0.5, 2.7, 5.2), E + V(0.9, 2.5, 0.7), 32), (1, E + V(0.8, 2.7, 4.3), E + V(0.8, 2.6, 0.7), 30)], **D)
shot("blank", 218.1, 221.2, cu(ryu5, 218.1, 221.2, (1.3, 0.1, 2.9), (0.95, 0.05, 2.1), (0.05, -0.05, 0), fov0=32), **D)
shot("timber", 221.2, 224.6, [(0, E + V(0.0, 2.2, 7.0), E + V(-0.4, 1.9, 0.5), 38), (1, E + V(-0.6, 2.0, 6.6), E + V(-0.7, 1.4, 0.5), 38)], **D)
shot("shelaughs", 224.6, 228.1, [(0, E + V(-0.6, 2.0, 7.6), E + V(-0.6, 1.6, 0.5), 38), (1, E + V(-0.9, 1.8, 6.6), E + V(-0.6, 1.5, 0.5), 37)], **D)
# --- 8. evening
G = dict(light="evening", center=(0, 0, -0.5), size=12)
shot("evening", 228.1, 232.6, [(0, (2.6, 3.4, 8.4), (0, 2.2, -0.6), 37), (1, (1.0, 2.7, 6.0), (0, 2.25, -0.2), 36)], **G)
shot("nothing", 232.6, 238.0, [(0, (-0.8, 2.5, 5.6), (0, 2.2, 0), 35), (1, (0.4, 2.4, 5.0), (0, 2.1, 0), 34)], **G)
shot("tooscary", 238.0, 243.0, cu(ryu8, 238.0, 243.0, (1.7, 0.1, 3.0), (1.4, 0.0, 2.5), (0, -0.15, 0)), **G)
shot("hands", 243.0, 247.0, [(0, (0.4, 2.6, 4.0), (0, 1.5, 0.2), 30), (1, (-0.3, 2.3, 3.8), (0, 1.75, 0.1), 34)], **G)
shot("whisper", 247.0, 252.7, [(0, (-0.5, 2.5, 5.0), (0, 2.1, 0), 33), (1, (0.3, 2.4, 3.8), (-0.15, 2.15, 0), 31)], **G)
shot("end", 252.7, END, [(0, (0.3, 2.4, 4.8), (0, 2.0, 0), 34), (1, (1.4, 4.4, 11.8), (0, 2.8, -1.5), 38)], **G)

cues = [(16.6 + 0.42 * i, "step") for i in range(8)] + [(14.7, "chime"), (21.6, "thump"), (22.2, "thump"), (33.3, "thump"), (45.3, "rumble"), (52.3, "click"), (53.4, "click"), (55.1, "chime"), (60.0, "rumble"),
        (74.0, "thump"), (76.9, "click"), (77.3, "click"), (77.8, "thump"), (78.3, "click"), (78.7, "click"), (79.3, "click"), (85.6, "crack"), (95.0, "pass"), (98.8, "chime"), (102.4, "chime"), (107.1, "wind"), (114.2, "click"),
        (143.3, "chime"), (145, "wind"), (155.2, "chime"), (158.2, "chime"), (174.8, "rumble"), (176, "wind"), (184.8, "rumble"), (194.7, "wind"), (216.4, "chime"), (221.7, "crack"), (222.5, "thump"), (243.3, "chime"), (253, "chime")] \
    + [(197.7 + 0.95 * i + d, "thump") for i in range(3) for d in (0, 0.24)] + [(144.9 + 0.67 * i, "step") for i in range(15)]
cues = tuple(sorted(cues))

scene = Scene(length=END, fps=30, shots=SHOTS, world=world, animate=animate, cast=(kit.ryu, kit.lily, kit.fear, kit.barista, kit.guest1, kit.guest2, kit.walker1, kit.walker2),
              cues=cues, music=0, signs=("", "RULE #1", ""), shader=kit.SHADER)

# thought clouds and captions drawn by overlay.py
BUBBLES = [
    {"who": "ryu", "span": (26.0, 29.1), "think": "hope I'm not bothering her..."},
    {"who": "ryu", "span": (49.8, 51.9), "think": "BLINK IF YOU CAN HEAR ME", "side": 1},
    {"who": "ryu", "span": (74.9, 76.6), "think": "think of something SAFE", "side": 1},
    {"span": (86.4, 90.0), "screen": 0.1, "text": "NEVER THINK ABOUT HER"},
    {"who": "ryu", "span": (90.8, 94.5), "think": "don't. don't. DON'T."},
    {"span": (107.0, 109.4), "screen": 0.1, "text": "THE FIRST DAY"},
    {"who": "ryu", "span": (218.9, 221.2), "think": "404: thoughts not found", "side": 1},
]
