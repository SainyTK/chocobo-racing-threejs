from __future__ import annotations

from mathutils import Vector

from pipeline.geometry import Part, curve, ellipse, loft
from pipeline.weights import rigid

Vec3 = tuple[float, float, float]


def swept_lock(name: str, centre: Vector, path: list[Vec3], width: float, depth: float, normal: Vec3) -> Part:
    def taper(t: float) -> float:
        return curve([(0, 0.58), (0.22, 1.0), (0.52, 0.84), (0.78, 0.49), (1, 0.065)], t)

    part = loft(name, "hair", [centre + Vector(p) for p in path], ellipse(lambda t: width * taper(t), lambda t: depth * taper(t)), 8, 6, normal)
    return rigid(part, "head")


def hair(centre: Vector) -> list[Part]:
    locks = [
        ("crest", [(0.11, -0.20, 0.28), (-0.04, -0.05, 0.43), (-0.26, 0.25, 0.64), (-0.54, 0.56, 0.90)], 0.26, 0.15, (0, -0.7, 1)),
        ("crown", [(0.24, -0.18, 0.21), (0.17, 0.03, 0.38), (0.10, 0.33, 0.43), (0.03, 0.68, 0.52)], 0.23, 0.13, (0, 0, 1)),
        ("right_sweep", [(-0.19, -0.25, 0.15), (-0.34, -0.01, 0.28), (-0.45, 0.28, 0.32), (-0.65, 0.56, 0.40)], 0.19, 0.14, (-1, 0, 0.4)),
        ("left_sweep", [(0.20, -0.22, 0.14), (0.33, -0.01, 0.27), (0.40, 0.26, 0.26), (0.56, 0.48, 0.30)], 0.19, 0.13, (1, 0, 0.4)),
        ("nape_right", [(-0.29, -0.04, 0.03), (-0.38, 0.15, 0.04), (-0.42, 0.33, -0.03), (-0.52, 0.49, -0.09)], 0.14, 0.095, (-1, 0, 0)),
        ("nape_left", [(0.25, -0.04, 0.02), (0.37, 0.14, 0.025), (0.40, 0.33, -0.035), (0.46, 0.48, -0.14)], 0.14, 0.095, (1, 0, 0)),
        ("nape", [(-0.06, 0.22, 0.19), (-0.10, 0.40, 0.16), (-0.13, 0.49, 0.02), (-0.17, 0.54, -0.15)], 0.23, 0.10, (0, 1, 0.4)),
        ("forelock", [(0.13, -0.15, 0.31), (0.075, -0.31, 0.30), (-0.04, -0.405, 0.19), (-0.12, -0.45, 0.035)], 0.126, 0.067, (0, -1, 0.8)),
        ("left_fringe", [(0.10, -0.15, 0.29), (0.22, -0.28, 0.27), (0.30, -0.32, 0.14), (0.35, -0.31, -0.067)], 0.11, 0.065, (0.5, -1, 0.6)),
        ("right_fringe", [(-0.025, -0.19, 0.32), (-0.17, -0.31, 0.25), (-0.29, -0.34, 0.13), (-0.35, -0.33, -0.12)], 0.12, 0.06, (-0.35, -1, 0.8)),
    ]
    return [swept_lock(name, centre, points, width, depth, normal) for name, points, width, depth, normal in locks]
