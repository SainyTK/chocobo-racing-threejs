from __future__ import annotations

import math
from collections.abc import Callable

from mathutils import Vector

from pipeline.geometry import Part, claw, ellipse, ellipsoid, line, loft, mirror, patch, polyline, sag, smoothstep, thicken
from pipeline.scene import BoneSpec
from pipeline.weights import along, limit, rigid

Boundary = Callable[[float], Vector]
Weights = Callable[[float, float], dict[str, float]]


def sail(name: str, edges: tuple[Boundary, Boundary, Boundary, Boundary], rows: int, camber: float, weights: Weights) -> tuple[Part, Part]:
    sheet = patch(name, "membrane", edges, 8, rows)
    aft = Vector((0, 0.85, 0.53))
    for point, (u, v) in zip(sheet.verts, sheet.params, strict=True):
        point += aft * (camber * math.sin(math.pi * u) * math.sin(math.pi * v))
    layers = thicken(sheet, 0.019, "membrane_top", "membrane_bottom", aft)
    for layer in layers:
        layer.weights = [limit(weights(u, v)) for u, v in sheet.params]
    return layers


def wing_parts(spec: dict[str, BoneSpec], flank: Vector) -> list[Part]:
    root, elbow, _ = spec["wing.L"]
    root, elbow = Vector(root), Vector(elbow)
    wrist = Vector(spec["wing_fore.L"][1])
    arm_path = [root, root.lerp(elbow, 0.49) + Vector((0, -0.045, 0.09)), elbow, elbow.lerp(wrist, 0.54) + Vector((0, -0.035, 0.085)), wrist]
    upper = loft("wing_arm", "wing_bone", arm_path, ellipse(lambda t: 0.126 - 0.067 * t, lambda t: 0.119 - 0.059 * t), 8, 16, (0, 0, 1))
    elbow_t = (elbow - root).length / ((elbow - root).length + (wrist - elbow).length)
    parts = [along(upper, [("wing.L", 0), ("wing_fore.L", elbow_t)], 0.09)]
    knuckle = ellipsoid("wing_knuckle", "wing_bone", wrist, (0.12, 0.096, 0.095), axis=(1, 0, 0), around=8, along=5)
    parts.append(rigid(knuckle, "wing_fore.L"))
    ribs: list[Boundary] = []
    for i, bend in enumerate(((0.015, -0.065, 0.095), (0.07, 0.01, 0.10), (0.095, 0.015, 0.05)), 1):
        joint = f"finger{i}.L"
        tip = Vector(spec[joint][1])
        path = [wrist, wrist.lerp(tip, 0.48) + Vector(bend), wrist.lerp(tip, 0.84) + Vector(bend) * 0.52, tip]
        bone = loft(f"finger{i}", "wing_bone", path, ellipse(lambda t: 0.073 * (1 - t) ** 0.8 + 0.007, lambda t: 0.066 * (1 - t) ** 0.8 + 0.007), 8, 8)
        parts.append(rigid(bone, joint))
        rib = polyline(path)
        ribs.append(lambda t, rib=rib: rib(t * 0.96))
    for i, (offset, direction, length, radius) in enumerate(
        (
            ((-0.042, -0.03, 0.035), (-0.26, -1, 0.7), 0.16, 0.04),
            ((0.0, -0.05, 0.05), (0.21, -1, 0.75), 0.24, 0.054),
            ((0.045, -0.018, 0.04), (0.77, -0.8, 0.55), 0.17, 0.041),
        )
    ):
        parts.append(rigid(claw(f"wing_claw{i}", "claw", wrist + Vector(offset), direction, length, radius), "wing_fore.L"))
    for i, depth in enumerate((0.36, 0.32)):
        outer, inner = ribs[i : i + 2]
        parts.extend(
            sail(
                f"membrane_{i}",
                (outer, sag(outer(1), inner(1), depth, wrist), inner, line(wrist, wrist)),
                6,
                0.054,
                lambda u, v, i=i: {f"finger{i + 1}.L": 1 - v, f"finger{i + 2}.L": v},
            )
        )

    def inner_weights(u: float, v: float) -> dict[str, float]:
        fore = smoothstep(elbow_t - 0.09, elbow_t + 0.09, 1 - v)
        finger = (1 - v) ** 2 * u / max(u + v * (1 - u), 1e-8)
        chest = u * v**2
        arm = 1 - finger - chest
        return {"wing.L": arm * (1 - fore), "wing_fore.L": arm * fore, "finger3.L": finger, "chest": chest}

    parts.extend(
        sail("membrane_inner", (ribs[-1], sag(ribs[-1](1), flank, 0.42, elbow), line(root, flank), polyline(arm_path[::-1])), 10, 0.105, inner_weights)
    )
    return parts + [mirror(p, p.name + ".R") for p in parts]
