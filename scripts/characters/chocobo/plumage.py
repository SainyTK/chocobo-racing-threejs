from __future__ import annotations

import math

from mathutils import Vector

from bird.model import Bird, at, body_weights, eye_frame, head_parts, normal, point, wing_joints
from pipeline.geometry import Part, ellipse, loft, mirror, smoothstep, spline
from pipeline.weights import along, rigid


def face(bird: Bird) -> list[Part]:
    parts = head_parts(bird)
    centre, gaze = eye_frame(bird)
    side = gaze.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(gaze)
    for part in parts:
        if part.skin == "eye":
            sign = -1 if part.name.endswith(".R") else 1
            coords = []
            for vertex in part.verts:
                left = Vector((sign * vertex.x, vertex.y, vertex.z))
                delta = left - centre
                x = delta.dot(side) / bird.eye_radii[1]
                y = delta.dot(up) / bird.eye_radii[2]
                coords.append((0.5 + 0.49 * x, 0.5 - 0.49 * y))
                left -= up * (0.032 * x + 0.035 * max(0, y) ** 2) + gaze * (0.01 + 0.10 * delta.dot(gaze))
                vertex.z = left.z
                vertex.y = left.y
                vertex.x = sign * left.x
            part.uvs = [[coords[i] for i in face] for face in part.faces]
        elif part.skin == "beak":
            for vertex, (_, t) in zip(part.verts, part.params, strict=True):
                vertex.z += 0.038 * t * t
    return parts


def crest() -> list[Part]:
    plumes = (
        ((-0.04, -0.21, 2.92), (0.01, 0.03, 3.24), (0.33, 0.28, 3.56), 0.24),
        ((-0.15, -0.08, 2.91), (-0.20, 0.10, 3.16), (-0.47, 0.34, 3.39), 0.18),
        ((0.13, 0.01, 2.87), (0.24, 0.17, 3.08), (0.52, 0.36, 3.24), 0.17),
    )
    parts = []
    for i, (base, shoulder, tip, width) in enumerate(plumes):

        def shape(t: float, width: float = width) -> float:
            return width * spline(((0, 0.72), (0.39, 1), (0.68, 0.71), (0.90, 0.33), (1, 0.055)), t)

        plume = loft(f"crest{i}", "feather", (base, shoulder, tip), ellipse(shape, lambda t: 0.66 * shape(t)), 12, 9, (0, -1, 0.2))
        parts.append(rigid(plume, "crest"))
    return parts


WING_EDGE = (
    (-0.15, 0.03),
    (-0.13, 0.12),
    (-0.04, 0.21),
    (0.12, 0.27),
    (0.30, 0.29),
    (0.50, 0.30),
    (0.68, 0.35),
    (0.75, 0.39),
    (0.74, 0.32),
    (0.68, 0.24),
    (0.55, 0.13),
    (0.70, 0.14),
    (0.84, 0.17),
    (0.93, 0.20),
    (0.91, 0.13),
    (0.84, 0.05),
    (0.75, -0.01),
    (0.59, -0.07),
    (0.72, -0.09),
    (0.83, -0.08),
    (0.81, -0.14),
    (0.73, -0.20),
    (0.57, -0.26),
    (0.40, -0.28),
    (0.21, -0.27),
    (0.05, -0.22),
    (-0.08, -0.14),
    (-0.14, -0.06),
)


def wings(bird: Bird) -> list[Part]:
    root, middle, _ = wing_joints(bird)
    centre = root + Vector((0.45, 0.07, 0))
    edge_count = len(WING_EDGE)
    rings = (0.02, 0.38, 0.68, 0.88, 0.98, 1, 0.98, 0.88, 0.68, 0.38, 0.02)

    def profile(t: float, angle: float) -> tuple[float, float]:
        x, z = WING_EDGE[round((angle + math.pi / 2) / math.tau * edge_count) % edge_count]
        scale = rings[round(t * (len(rings) - 1))]
        return (x - 0.29) * scale, z * scale

    wing = loft("wing", "feather", (centre - Vector((0, 0.17, 0)), centre + Vector((0, 0.17, 0))), profile, edge_count, len(rings) - 1)
    for vertex in wing.verts:
        sweep = vertex.x - root.x
        vertex.y += 0.21 * sweep**2
        tip = smoothstep(middle.x - 0.17, middle.x + 0.26, vertex.x)
        wing.weights.append({"wing.L": 1 - tip, "wing_tip.L": tip})
    return [wing, mirror(wing, "wing.R")]


def bandana(bird: Bird) -> Part:
    top, width, drop = bird.scarf
    around = 40
    rows = ((0, -0.016), (0.035, 0.026), (0.18, 0.031), (0.7, 0.025), (0.965, 0.026), (1, -0.019))
    verts, faces, uvs, weights = [], [], [], []
    for row, (v, clearance) in enumerate(rows):
        for i in range(around):
            u = i / around
            angle = (u - 0.25) * math.tau
            side = abs(math.remainder(angle - math.pi / 2, math.tau))
            depth = width + drop * max(0, 1 - side / 1.15) ** 1.15
            t = top - v * depth / bird.height
            pos = point(bird, t, angle) + normal(bird, t, angle) * clearance
            verts.append(pos)
            weights.append(body_weights(bird, at(bird, pos.z)))
            if row:
                a = (row - 1) * around + i
                b = (row - 1) * around + (i + 1) % around
                faces.append((a, b, b + around, a + around))
                next_u = (i + 1) / around
                prev_v = rows[row - 1][0]
                uvs.append([(u, prev_v), (next_u, prev_v), (next_u, v), (u, v)])
    return Part("bandana", "scarf", verts, faces, uvs, weights=weights, closed=False, outline=False)


def tail_fan() -> list[Part]:
    feathers = (
        ((0, 0.50, 1.03), (0.025, 0.77, 0.99), (0.06, 1.13, 1.13), 0.182),
        ((0.07, 0.52, 1.00), (0.19, 0.72, 1.00), (0.46, 0.91, 1.09), 0.137),
    )
    parts = []
    for i, (base, bend, tip, width) in enumerate(feathers):

        def shape(t: float, width: float = width) -> float:
            return width * spline(((0, 0.65), (0.38, 1), (0.63, 0.88), (0.89, 0.40), (1, 0.075)), t)

        feather = loft(f"tail{i}", "feather", (base, bend, tip), ellipse(shape, lambda t: 0.46 * shape(t)), 10, 7, (0, 0, 1))
        parts.append(along(feather, [("hips", 0), ("tail", 0.32)], 0.12))
        if i:
            parts.append(mirror(feather, "tail.R"))
    return parts
