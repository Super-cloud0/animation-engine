import numpy as np

from ..core import unit, up

SUNS = {
    "dawn": ((-0.942, 0.255, 0.206), 1.0, 0.0),
    "noon": ((-0.697, 0.68, 0.221), 0.0, 0.0),
    "dusk": ((0.856, 0.24, -0.35), 0.86, 0.24),
    "night": ((0.45, 0.62, -0.64), 0.0, 0.94),
    "cafe": ((-0.34, 0.74, 0.58), 0.3, 0.0),
    "evening": ((-0.5, 0.52, 0.69), 0.95, 0.12),
    "day": ((-0.46, 0.70, 0.55), 0.0, 0.0),
    "plaza": ((0.46, 0.70, -0.55), 0.0, 0.0),
    "edit": ((-0.62, 0.42, 0.66), 0.0, 0.42),
    "room": ((-0.42, 0.72, 0.56), 0.22, 0.0),
    "alpine": ((-0.824, 0.557, -0.105), 0.0, 0.0),
}


def sunlight(o, scale, z, snap=0):
    x = unit(np.cross(up, z))
    y = np.cross(z, x)
    matrix = np.eye(4)
    matrix[:3, :3] = np.vstack([x, y, -z]) / scale
    matrix[:3, 3] = -matrix[:3, :3] @ o
    if snap:
        matrix[:2, 3] = np.round(matrix[:2, 3] * snap / 2) * 2 / snap
    return matrix
