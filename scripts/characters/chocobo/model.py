from __future__ import annotations

import math

from mathutils import Vector

from bird.model import Bird, body, leg_parts
from bird.model import skeleton as bird_skeleton
from pipeline.geometry import Part
from pipeline.scene import BoneSpec

from .jet_blades import FRONT_WHEEL, REAR_WHEEL, skate_parts
from .plumage import bandana, crest, face, tail_fan, wings

BIRD = Bird(
    base=0.8,
    height=2.32,
    width=(
        (0, 0.06),
        (0.05, 0.58),
        (0.14, 0.76),
        (0.24, 0.8),
        (0.32, 0.78),
        (0.42, 0.85),
        (0.55, 0.9),
        (0.68, 0.85),
        (0.8, 0.74),
        (0.9, 0.58),
        (0.96, 0.38),
        (1, 0.08),
    ),
    front=(
        (0, 0.06),
        (0.05, 0.5),
        (0.14, 0.66),
        (0.24, 0.68),
        (0.32, 0.64),
        (0.42, 0.7),
        (0.55, 0.76),
        (0.68, 0.76),
        (0.8, 0.72),
        (0.9, 0.6),
        (0.96, 0.42),
        (1, 0.08),
    ),
    back=(
        (0, 0.06),
        (0.05, 0.5),
        (0.14, 0.66),
        (0.24, 0.68),
        (0.32, 0.66),
        (0.42, 0.74),
        (0.55, 0.8),
        (0.68, 0.8),
        (0.8, 0.75),
        (0.9, 0.62),
        (0.96, 0.44),
        (1, 0.08),
    ),
    neck=0.31,
    eye=(0.66, 1.04),
    eye_radii=(0.13, 0.222, 0.292),
    beak=0.585,
    beak_size=(0.37, 0.33, 0.25),
    shoulder=0.2,
    hip=(0.44, 0.07),
    ankle=(0.72, 0.0, 0.66),
    crest=(),
    tufts=(),
    wing=(),
    tail=(),
    scarf=(0.35, 0.095, 0.40),
)


def skeleton() -> dict[str, BoneSpec]:
    bones = bird_skeleton(BIRD)
    ankle = Vector(BIRD.ankle)
    for s, side in ((1, "L"), (-1, "R")):

        def m(v: Vector, s: int = s) -> tuple[float, float, float]:
            return (v.x * s, v.y, v.z)

        bones |= {
            f"foot.{side}": (m(ankle), m(ankle + Vector((0, -0.45, 0))), f"thigh.{side}"),
            f"wheel_front.{side}": (m(FRONT_WHEEL[0]), m(FRONT_WHEEL[0] + Vector((0, -0.15, 0))), f"foot.{side}"),
            f"wheel_rear.{side}": (m(REAR_WHEEL[0]), m(REAR_WHEEL[0] + Vector((0, -0.15, 0))), f"foot.{side}"),
        }
    return bones


def plumage_body() -> Part:
    plumage = body(BIRD, 40, 32)
    for vertex, (u, t) in zip(plumage.verts, plumage.params, strict=True):
        angle = abs(math.remainder((u - 0.5) * math.tau, math.tau))
        swell = 0.0
        for level, azimuth, width, height, offset in ((0.80, 1.72, 0.88, 0.16, 0.158), (0.60, 1.62, 0.81, 0.16, 0.17)):
            dz = (t - level) / height
            da = (angle - azimuth + 0.25 * dz) / width
            weight = max(0.0, 1 - dz * dz - da * da)
            swell += offset * weight**1.55
        radial = Vector((vertex.x, vertex.y, 0)).normalized()
        vertex += radial * swell
    return plumage


def parts(_spec: dict[str, BoneSpec]) -> list[Part]:
    return [plumage_body(), *face(BIRD), *crest(), *wings(BIRD), *tail_fan(), bandana(BIRD), *leg_parts(BIRD), *skate_parts()]
