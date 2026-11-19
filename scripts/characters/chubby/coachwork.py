from __future__ import annotations

import math
from collections.abc import Sequence

from mathutils import Vector

from pipeline.geometry import Part, ellipse, ellipsoid, lathe, loft, superellipse
from pipeline.weights import rigid


def wheel(name: str, centre: Vector, radius: float, width: float, bone: str) -> list[Part]:
    half = width / 2
    shoulder = half * 0.88
    face = half + 0.035
    section = [(face, radius * 0.44), (half, radius * 0.86), (shoulder, radius * 0.96), (half * 0.6, radius)]
    tyre = lathe(name, "tyre", centre, (1, 0, 0), section + [(-x, r) for x, r in reversed(section)], 24)
    tyre.closed = False
    parts = [tyre]
    for sign in (-1, 1):
        origin = centre + Vector((sign * face, 0, 0))
        axis = (sign, 0, 0)
        rim = lathe(
            f"{name}_rim{sign}",
            "hub",
            origin,
            axis,
            [
                (-0.012, radius * 0.49),
                (0.014, radius * 0.51),
                (0.029, radius * 0.46),
                (0.009, radius * 0.39),
                (0.042, radius * 0.17),
                (0.042, 0),
            ],
            14,
        )
        nut = lathe(f"{name}_nut{sign}", "fastener", origin, axis, [(0.04, radius * 0.13), (0.071, radius * 0.13), (0.081, radius * 0.10), (0.081, 0)], 6)
        rim.outline = False
        nut.outline = False
        parts.extend((rim, nut))
    return [rigid(p, bone) for p in parts]


def seat() -> list[Part]:
    path = [(0, -0.72, 0.61), (0, -0.18, 0.59), (0, 0.43, 0.63), (0, 0.83, 0.76), (0, 0.98, 0.86)]

    def width(t: float) -> float:
        return 0.38 + 0.52 * (1 - (2 * t - 1) ** 2) + 0.14 * t

    pan = loft("saddle_pan", "frame", [(x, y, z - 0.095) for x, y, z in path], superellipse(width, lambda t: 0.045, 3), 10, 6)
    pad = loft("saddle", "seat", path, superellipse(width, lambda t: 0.095, 3.5), 12, 6)
    return [rigid(p, "trike") for p in (pan, pad)]


def horn_parts(root: Vector) -> list[Part]:
    axis = Vector((0.09, -0.73, 0.68)).normalized()
    section = [
        (0, 0),
        (0, 0.049),
        (0.075, 0.055),
        (0.09, 0.04),
        (0.20, 0.041),
        (0.29, 0.070),
        (0.365, 0.137),
        (0.375, 0.15),
        (0.392, 0.153),
        (0.40, 0.141),
        (0.356, 0.105),
        (0.29, 0.054),
        (0.23, 0.021),
        (0.224, 0),
    ]
    bell = lathe("bell", "bell", root, axis, section, 12)
    bulb = ellipsoid("horn_bulb", "rubber", root - axis * 0.087, (0.116, 0.073, 0.073), axis=axis, around=8, along=4)
    clamp = lathe("horn_clamp", "fastener", root, (1, 0, 0), [(-0.056, 0), (-0.056, 0.078), (0.056, 0.078), (0.056, 0)], 10)
    return [rigid(p, "fork") for p in (bell, bulb, clamp)]


def cylinder_parts(x: float, y: float, exhaust_path: Sequence[Vector]) -> list[Part]:
    fins = [(0, 0.145), (0.06, 0.168)]
    for z in (0.14, 0.31, 0.48):
        fins.extend([(z - 0.018, 0.158), (z, 0.206), (z + 0.035, 0.206), (z + 0.052, 0.158)])
    fins.extend([(0.62, 0.158), (0.64, 0.206), (0.70, 0.206), (0.72, 0.17), (0.72, 0)])
    barrel = lathe("cooling_jacket", "fins", (x, y, 0.72), (0, 0, 1), fins, 12)

    def fin_edge(index: int) -> float:
        vertex = barrel.verts[index]
        radius = math.hypot(vertex.x - x, vertex.y - y)
        return max(0, min(1, (radius - 0.158) / 0.048))

    barrel.uvs = [[(u, fin_edge(i)) for (u, _), i in zip(row, face, strict=True)] for row, face in zip(barrel.uvs, barrel.faces, strict=True)]
    collar = lathe("manifold", "cap", (x, y, 1.42), (0, 0, 1), [(0, 0.17), (0.04, 0.19), (0.08, 0.156), (0.09, 0.075)], 12)
    pipe = loft("exhaust", "metal", exhaust_path, ellipse(lambda t: 0.074 + 0.027 * t, lambda t: 0.074 + 0.027 * t), 10, 3, (0, -1, 0), caps=(False, False))
    direction = (exhaust_path[-1] - exhaust_path[-2]).normalized()
    tip = lathe(
        "exhaust_lip",
        "socket",
        exhaust_path[-1],
        direction,
        [(-0.014, 0.098), (0.0, 0.115), (0.049, 0.115), (0.062, 0.105), (0.062, 0.081), (0.045, 0.074), (-0.055, 0.069), (-0.055, 0)],
        12,
    )
    return [rigid(p, "trike") for p in (barrel, collar, pipe, tip)]
