from __future__ import annotations

import math

from mathutils import Vector

from pipeline.geometry import Part, ellipse, flat, lathe, loft, mirror, spline, superellipse
from pipeline.weights import rigid

FOOT_X = 0.72
FRONT_WHEEL = (Vector((FOOT_X, -0.46, 0.14)), 0.14, 0.17)
REAR_WHEEL = (Vector((FOOT_X, 0.44, 0.33)), 0.33, 0.52)
MUFFLER = (Vector((FOOT_X + 0.24, 0.12, 0.5)), Vector((FOOT_X + 0.34, 0.3, 0.56)), Vector((FOOT_X + 0.36, 0.66, 0.7)))


def wheel(name: str, centre: Vector, radius: float, width: float, bone: str) -> list[Part]:
    shoulder = width / 2
    profile = ((-1, 0), (-1, 0.71), (-0.92, 0.94), (-0.64, 1), (0.64, 1), (0.92, 0.94), (1, 0.71), (1, 0))
    tyre = lathe(name, "tyre", centre, (1, 0, 0), [(x * shoulder, r * radius) for x, r in profile], 20 if radius > 0.2 else 16)
    face = centre + Vector((shoulder + 0.003, 0, 0))
    inset = ((-0.01, 0), (-0.01, 0.60), (0.025, 0.62), (0.045, 0.55), (0.012, 0.47), (0.011, 0.26), (0.06, 0.20), (0.065, 0))
    hub = lathe(name + "_hub", "hub", face, (1, 0, 0), [(x * radius, r * radius) for x, r in inset], 12)
    hub.outline = False
    for i, face_indices in enumerate(hub.faces):
        hub.uvs[i] = [(u, (hub.verts[k] - face).cross(Vector((1, 0, 0))).length / (0.62 * radius)) for k, (u, _) in zip(face_indices, hub.uvs[i], strict=True)]
    return [rigid(tyre, bone), rigid(hub, bone)]


def boot_parts() -> list[Part]:
    x = FOOT_X
    boot = loft(
        "boot",
        "boot",
        ((x, -0.18, 0.27), (x, -0.11, 0.48), (x, -0.015, 0.70), (x, -0.009, 0.806)),
        superellipse(
            lambda t: spline(((0, 0.245), (0.19, 0.293), (0.52, 0.263), (0.76, 0.245), (1, 0.255)), t),
            lambda t: spline(((0, 0.35), (0.18, 0.41), (0.50, 0.31), (0.74, 0.22), (1, 0.205)), t),
            2.6,
        ),
        16,
        9,
        (0, -1, 0),
    )
    boot.verts[-1].z = 0.813
    cuff = lathe(
        "cuff",
        "cuff",
        (x, -0.005, 0.84),
        (0, 0, 1),
        ((-0.065, 0), (-0.07, 0.235), (-0.034, 0.274), (0.012, 0.279), (0.040, 0.253), (0.041, 0.206), (0.011, 0.18), (-0.021, 0)),
        16,
    )
    for v in cuff.verts:
        v.y = -0.005 + (v.y + 0.005) * 0.88
    sole = flat(
        loft(
            "chassis",
            "rail",
            ((x, -0.56, 0.22), (x, -0.25, 0.25), (x, 0.22, 0.34)),
            superellipse(lambda t: 0.155 + 0.03 * math.sin(math.pi * t), lambda t: 0.055),
            12,
            4,
        ),
        12,
    )
    fender = loft(
        "fender",
        "metal",
        ((x, -0.633, 0.155), (x, -0.49, 0.273), (x, -0.34, 0.235)),
        ellipse(lambda t: 0.155 * (0.54 + 0.46 * math.sin(math.pi * t)), lambda t: 0.062),
        14,
        6,
    )
    return [boot, cuff, sole, fender]


def engine_parts() -> list[Part]:
    rear, _, width = REAR_WHEEL
    axis = rear.x - width / 2 - 0.102
    pod = flat(
        loft(
            "engine",
            "engine",
            ((axis, -0.15, 0.31), (axis, 0.30, 0.405), (axis, 0.66, 0.405), (axis, 0.765, 0.40)),
            superellipse(
                lambda t: spline(((0, 0.06), (0.24, 0.114), (0.68, 0.137), (0.9, 0.13), (1, 0.118)), t),
                lambda t: spline(((0, 0.065), (0.30, 0.145), (0.68, 0.174), (0.92, 0.155), (1, 0.133)), t),
            ),
            12,
            7,
        ),
        12,
    )
    support = flat(
        loft(
            "axle_bracket", "rail", ((FOOT_X, 0.03, 0.34), (axis + 0.06, 0.18, 0.35), (axis, 0.41, 0.34)), superellipse(lambda t: 0.093, lambda t: 0.074), 10, 4
        ),
        10,
    )
    support.outline = False
    pipe = loft("exhaust", "metal", MUFFLER, ellipse(lambda t: 0.055 + 0.040 * t, lambda t: 0.055 + 0.04 * t), 12, 7, (0, 0, 1))
    d = (MUFFLER[2] - MUFFLER[1]).normalized()
    bell = lathe(
        "nozzle",
        "nozzle",
        MUFFLER[2],
        d,
        ((-0.052, 0), (-0.05, 0.082), (-0.015, 0.106), (0.060, 0.108), (0.077, 0.096), (0.077, 0.074), (0.043, 0.059), (0.028, 0)),
        16,
    )
    return [pod, support, pipe, bell]


def skate_parts() -> list[Part]:
    left = [rigid(p, "foot.L") for p in (*boot_parts(), *engine_parts())]
    left += wheel("wheel_front", *FRONT_WHEEL, "wheel_front.L") + wheel("wheel_rear", *REAR_WHEEL, "wheel_rear.L")
    return left + [mirror(p, p.name + ".R") for p in left]
