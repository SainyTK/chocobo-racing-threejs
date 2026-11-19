from __future__ import annotations

import math
from itertools import accumulate, pairwise

from mathutils import Vector

from pipeline.geometry import Part, box, lathe, mirror
from pipeline.weights import rigid


def wheel(bone: str, axle: Vector, radius: float, width: float) -> Part:
    face = [
        (1.19, 0, 0),
        (1.19, 0.16, 0.05),
        (1.06, 0.21, 0.075),
        (0.87, 0.57, 0.19),
        (1.04, 0.60, 0.21),
        (1.06, 0.66, 0.235),
        (1.02, 0.77, 0.285),
        (0.88, 0.91, 0.34),
        (0.61, 0.985, 0.39),
        (0.36, 1, 0.445),
    ]
    section = [(-x, r, v) for x, r, v in face] + [(x, r, 1 - v) for x, r, v in reversed(face)]
    profile = [(x * width / 2, r * radius) for x, r, _ in section]
    lengths = [0.0, *accumulate(math.dist(a, b) for a, b in pairwise(profile))]
    mapped = {round(s / lengths[-1], 6): p[2] for s, p in zip(lengths, section, strict=True)}
    body = lathe(bone, "tyre", axle, (1, 0, 0), profile, 22)
    body.uvs = [[(u, mapped[round(v, 6)]) for u, v in loop] for loop in body.uvs]
    return rigid(body, bone)


def fittings() -> list[Part]:
    parts = []
    for name, skin, start, end, width, height in [
        ("lamp_bezel", "metal", (0, -1.83, 1.81), (0, -1.94, 1.80), 0.275, 0.105),
        ("headlamp", "lamp", (0, -1.925, 1.805), (0, -1.955, 1.80), 0.228, 0.065),
        ("tail_bezel", "metal", (0, 2.12, 1.09), (0, 2.265, 1.04), 0.237, 0.108),
        ("taillight", "light", (0, 2.252, 1.04), (0, 2.286, 1.033), 0.201, 0.077),
    ]:
        piece = box(name, skin, start, end, width, height, power=4, around=12)
        if skin in ("lamp", "light"):
            uv = [(0.5 + vertex.x / (width * 2.01), min(1, max(0, 0.5 + (vertex.z - end[2]) / (height * 2.01)))) for vertex in piece.verts]
            piece.uvs = [[uv[i] for i in face] for face in piece.faces]
        piece.outline = skin == "metal"
        parts.append(rigid(piece, "bike"))
    for i in range(3):
        z = 1.21 + i * 0.155
        y = -2.104 + i * 0.041
        louvre = box(f"louvre{i}", "panel", (0, y + 0.055, z + 0.015), (0, y - 0.031, z), 0.215 + i * 0.018, 0.027, around=8)
        louvre.outline = False
        parts.append(rigid(louvre, "bike"))
    silencer = lathe(
        "silencer",
        "exhaust",
        (0.39, 1.31, 0.665),
        (0.024, 1, 0.136),
        [
            (0, 0),
            (0, 0.063),
            (0.08, 0.102),
            (0.13, 0.112),
            (0.59, 0.112),
            (0.71, 0.113),
            (0.82, 0.102),
            (0.832, 0.078),
            (0.795, 0.066),
            (0.70, 0.055),
            (0.70, 0),
        ],
        12,
    )
    rigid(silencer, "bike")
    slider = lathe(
        "fork_slider",
        "chrome",
        (0.209, -2.02, 0.46),
        (0, 0.416, 0.91),
        [(-0.025, 0), (-0.025, 0.066), (0.035, 0.080), (0.46, 0.063), (0.48, 0.071), (0.50, 0.071), (0.51, 0.042), (0.51, 0)],
        10,
    )
    rigid(slider, "fork")
    crank = lathe(
        "gearcase",
        "case",
        (0.257, -0.77, 0.72),
        (1, 0, 0),
        [(-0.06, 0), (-0.06, 0.188), (0.069, 0.198), (0.105, 0.17), (0.110, 0.122), (0.102, 0.106), (0.102, 0)],
        14,
    )
    rigid(crank, "bike")
    cylinders = []
    for i, lean in enumerate((-0.68, 0.61)):
        barrel = box(
            f"cylinder{i}", "cylinder", (0.248, -0.77 + 0.06 * lean, 0.77), (0.248, -0.77 + 0.42 * lean, 1.04), 0.105, 0.108, around=8, up_hint=(1, 0, 0)
        )
        barrel.outline = False
        cylinders.append(rigid(barrel, "bike"))
    for piece in (silencer, slider, crank, *cylinders):
        parts += [piece, mirror(piece, piece.name + ".R")]
    return parts
