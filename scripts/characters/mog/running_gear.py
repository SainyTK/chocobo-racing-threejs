from __future__ import annotations

import math

from mathutils import Vector

from pipeline.geometry import Part, lathe, loft
from pipeline.weights import rigid


def wheel(name: str, centre: Vector, r: float, width: float, bone: str) -> list[Part]:
    shoulder = [(0.51, 0.54), (0.55, 0.72), (0.49, 0.86), (0.34, 0.97), (0.17, 1.0)]
    tyre_profile = [(-x * width, y * r) for x, y in shoulder] + [(x * width, y * r) for x, y in reversed(shoulder)]
    tyre = lathe(name, "tyre", centre, (1, 0, 0), tyre_profile, 20)
    out = [rigid(tyre, bone)]
    rim_profile = [(0.48, 0), (0.48, 0.55), (0.53, 0.57), (0.57, 0.52), (0.50, 0.44), (0.50, 0.24), (0.69, 0.19), (0.69, 0)]
    for sign in (1, -1):
        rim = lathe(f"{name}_rim{sign}", "rim", centre, (sign, 0, 0), [(x * width, y * r) for x, y in rim_profile], 16)
        rim.outline = False
        out.append(rigid(rim, bone))
    return out


def guard(name: str, centre: Vector, r: float, width: float, start: float, end: float) -> Part:
    angles = [start + (end - start) * k / 8 for k in range(9)]
    path = [centre + Vector((0, math.cos(a) * (r + 0.044), math.sin(a) * (r + 0.044))) for a in angles]

    def section(t: float, a: float) -> tuple[float, float]:
        lateral = math.sin(a)
        span = (width / 2 + 0.035) * (0.79 + 0.21 * math.sin(math.pi * t) ** 0.65)
        return 0.02 * math.cos(a) - 0.023 * lateral**2, lateral * span

    return loft(name, "guard", path, section, 12, 8, (1, 0, 0))
