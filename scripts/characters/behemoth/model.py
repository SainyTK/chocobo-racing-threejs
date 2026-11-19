"""Behemoth's skeleton and parts, after his Chocobo Racing (1999) in-game model, in the Behemo-Buggy 99.

A hulking purple beast hunched over a small green tank: a broad back with yellow stripes and a row of red spines,
huge round shoulders, gorilla arms reaching forward to two control levers, red claws, a big low head with red horns,
a yellow and orange mane, pointed ears, big red eyes and lower fangs, and a tail hanging over the back of the hull.
The tank is a camouflage-green hull with mint fenders and headlights over two dark tracks.

One armature carries the beast and the tank. Road wheels and track pads have their own bones, which the game turns
and slides in code; the clips never key them. The rest pose is the driving pose, so the claws sit on the lever knobs.
Units are game metres; armature space has +X left, -Y forward, +Z up.
"""

from __future__ import annotations

import math

from mathutils import Vector

from pipeline.geometry import Part, box, claw, curve, ellipse, ellipsoid, flat, lathe, loft, mirror, superellipse
from pipeline.scene import BoneSpec
from pipeline.weights import along, rigid

TRACK_X, TRACK_WIDTH = 1.06, 0.46
"""Centre of the left track across the tank, and its width."""
TRACK_Z, TRACK_HALF_LENGTH, TRACK_HALF_HEIGHT = 0.4, 1.36, 0.4
TRACK_POWER = 5.0
PAD_PITCH = 0.2
"""Spacing of the track pads. The game slides the pad bone by the distance driven, wrapped to one pitch."""
PAD_RUN = 0.9
"""The pads cover the bottom run from -PAD_RUN to +PAD_RUN along the track; the fender hides the top run."""
ROAD_WHEELS = (-0.93, -0.31, 0.31, 0.93)
"""Positions of the road wheels along the left track, front to back."""
WHEEL_RADIUS = 0.18
DECK = 0.95
"""Height of the hull's top deck, where Behemoth sits."""
LEVER_BASE, LEVER_KNOB = Vector((0.5, -1.06, DECK)), Vector((0.5, -1.3, 1.84))
"""The claws grip the lever rods below their knobs, which stick up over the knuckles as in the select screen."""

J = {
    "hips": (0, 0.52, 1.18),
    "chest": (0, 0.22, 1.86),
    "neck": (0, -0.12, 2.36),
    "head": (0, -0.62, 2.56),
    "jaw": (0, -0.62, 2.36),
    "jaw_end": (0, -1.2, 2.26),
    "tail": [(0, 0.82, 1.3), (0, 1.16, 1.18), (0, 1.4, 0.98), (0, 1.5, 0.74), (0, 1.52, 0.54)],
    "shoulder": (1.0, 0.06, 2.06),
    "elbow": (1.42, -0.44, 1.7),
    "wrist": (0.54, -1.18, 1.56),
    "hand_end": (0.52, -1.42, 1.5),
    "hip": (0.42, 0.42, 1.2),
    "knee": (0.86, -0.22, 1.36),
    "ankle": (0.64, -0.86, 1.06),
    "toe": (0.64, -1.18, 1.0),
}


def m(p: tuple[float, float, float] | Vector, s: int) -> tuple[float, float, float]:
    return (p[0] * s, p[1], p[2])


def skeleton() -> dict[str, BoneSpec]:
    t = J["tail"]
    bones: dict[str, BoneSpec] = {
        "root": ((0, 0, 0), (0, -0.4, 0), None),
        "tank": ((0, 0, 0.6), (0, -0.6, 0.6), "root"),
        "hips": (J["hips"], J["chest"], "tank"),
        "chest": (J["chest"], J["neck"], "hips"),
        # Neck and head bones stand upright, so the game's head turns (local Y) are yaw and its nods (local X) pitch.
        "neck": (J["neck"], (J["neck"][0], J["neck"][1], J["neck"][2] + 0.4), "chest"),
        "head": (tuple(enlarge(Vector(J["head"]))), tuple(enlarge(Vector(J["head"])) + Vector((0, 0, 0.5))), "neck"),
        "jaw": (tuple(enlarge(Vector(J["jaw"]))), tuple(enlarge(Vector(J["jaw_end"]))), "head"),
    }
    centre, look = eye()
    for s, side in ((1, "L"), (-1, "R")):
        bones[f"eye.{side}"] = (m(enlarge(centre), s), m(enlarge(centre + look * 0.15), s), "head")
    for i in range(4):
        bones[f"tail{i + 1}"] = (t[i], t[i + 1], "hips" if i == 0 else f"tail{i}")
    for s, side in ((1, "L"), (-1, "R")):
        x = TRACK_X * s
        bones |= {
            f"arm.{side}": (m(J["shoulder"], s), m(J["elbow"], s), "chest"),
            f"forearm.{side}": (m(J["elbow"], s), m(J["wrist"], s), f"arm.{side}"),
            f"hand.{side}": (m(J["wrist"], s), m(J["hand_end"], s), f"forearm.{side}"),
            f"thigh.{side}": (m(J["hip"], s), m(J["knee"], s), "hips"),
            f"shin.{side}": (m(J["knee"], s), m(J["ankle"], s), f"thigh.{side}"),
            f"foot.{side}": (m(J["ankle"], s), m(J["toe"], s), f"shin.{side}"),
            f"lever.{side}": (m(LEVER_BASE, s), m(LEVER_KNOB, s), "tank"),
            f"pads.{side}": ((x, 0, TRACK_Z - TRACK_HALF_HEIGHT), (x, -0.4, TRACK_Z - TRACK_HALF_HEIGHT), "tank"),
        }
        for i, y in enumerate(ROAD_WHEELS):
            hub = (x + 0.27 * s, y, TRACK_Z - 0.02)
            bones[f"wheel{i + 1}.{side}"] = (hub, (hub[0], hub[1], hub[2] + 0.3), "tank")
    return bones


# The beast.

HEAD_PATH = [(0, -0.12, 2.62), (0, -0.5, 2.66), (0, -0.86, 2.58), (0, -1.08, 2.44), (0, -1.2, 2.32)]
HEAD_RX = [(0, 0.3), (0.14, 0.56), (0.4, 0.62), (0.68, 0.52), (0.88, 0.4), (1, 0.12)]
HEAD_UP = [(0, 0.28), (0.14, 0.46), (0.4, 0.48), (0.68, 0.38), (0.88, 0.24), (1, 0.06)]
HEAD_DOWN = [(0, 0.28), (0.14, 0.36), (0.4, 0.36), (0.68, 0.28), (0.88, 0.2), (1, 0.06)]
SKULL_AROUND, SKULL_ALONG = 24, 20


HEAD_PIVOT, HEAD_SCALE, HEAD_LIFT = Vector((0, -0.4, 2.5)), 1.15, Vector((0, 0.04, 0.14))
"""The head is modelled at body scale, then enlarged about the neck for the super-deformed proportions and lifted so
it shows over the hump from behind, as in the original's chase view."""
EYE_T, EYE_ANGLE = 0.64, math.pi - 0.8
"""Where the eye sits on the skull loft: along the head, and the ring angle (pi is the left side, sin > 0 is up)."""


def skull() -> Part:
    """Skull and snout in one loft from the back of the head to the nose: big, low and wide, with a blunt muzzle."""
    return loft(
        "skull",
        "head",
        HEAD_PATH,
        ellipse(lambda t: curve(HEAD_RX, t), lambda t: curve(HEAD_UP, t), lambda t: curve(HEAD_DOWN, t)),
        SKULL_AROUND,
        SKULL_ALONG,
    )


def surface(part: Part, t: float, angle: float) -> tuple[Vector, Vector]:
    """A point on the skull loft and its outward direction, at a loft parameter and ring angle."""
    i = round(t * SKULL_ALONG)
    j = round((angle + math.pi / 2) / (2 * math.pi) * SKULL_AROUND) % SKULL_AROUND
    ring = part.verts[i * SKULL_AROUND : (i + 1) * SKULL_AROUND]
    centre = sum(ring, Vector((0, 0, 0))) / SKULL_AROUND
    p = ring[j]
    return p, (p - centre).normalized()


def eye() -> tuple[Vector, Vector]:
    """Centre of the left eye, sunk a little into the face, and the direction it looks."""
    point, normal = surface(skull(), EYE_T, EYE_ANGLE)
    return point - normal * 0.04, (normal + Vector((0, -1.2, 0))).normalized()


def enlarge(v: Vector) -> Vector:
    return HEAD_PIVOT + (v - HEAD_PIVOT) * HEAD_SCALE + HEAD_LIFT


def head_parts() -> list[Part]:
    """Skull with snout, lower jaw with fangs, brows, ears, horns, the crown spikes and the mane."""
    jaw = loft(
        "jaw",
        "jaw",
        [(0, -0.5, 2.4), (0, -0.82, 2.32), (0, -1.1, 2.26), (0, -1.24, 2.26)],
        ellipse(
            lambda t: curve([(0, 0.42), (0.6, 0.36), (1, 0.12)], t),
            lambda t: curve([(0, 0.07), (1, 0.04)], t),
            lambda t: curve([(0, 0.2), (0.6, 0.16), (1, 0.06)], t),
        ),
        16,
        8,
    )
    parts = [rigid(skull(), "head"), rigid(jaw, "jaw")]
    left: list[Part] = []
    fang = loft(
        "fang",
        "fang",
        [(0.265, -1.09, 2.245), (0.289, -1.18, 2.32), (0.302, -1.22, 2.45), (0.283, -1.21, 2.56)],
        ellipse(lambda t: 0.073 * (1 - t**1.55) + 0.002, lambda t: 0.065 * (1 - t) + 0.002),
        8,
        6,
    )
    left.append(rigid(fang, "jaw"))
    centre, look = eye()
    ball = ellipsoid("eye", "eye", centre + look * 0.018, (0.086, 0.19, 0.186), axis=look, around=16, along=8)
    ball.outline = False
    left.append(rigid(ball, "eye.L"))
    side = Vector((0, 0, 1)).cross(look).normalized()
    brow = loft(
        "brow",
        "head",
        [centre + look * (0.06 - 2.5 * s**2) + Vector((0, 0, 0.154 + s * 0.35)) + side * s for s in (0.225, 0.09, -0.045, -0.21)],
        ellipse(lambda t: 0.024 + 0.082 * math.sin(math.pi * t), lambda t: 0.018 + 0.043 * math.sin(math.pi * t)),
        8,
        6,
    )
    left.append(rigid(brow, "head"))
    ear = claw("ear", "ear", (0.48, -0.46, 2.84), (1, 0.3, 0.9), 0.44, 0.15, (0, 0.3, 0.6))
    left.append(rigid(ear, "head"))
    horn = loft(
        "horn",
        "horn",
        [(0.335, -0.62, 2.965), (0.49, -0.665, 3.18), (0.58, -0.59, 3.41), (0.565, -0.48, 3.57), (0.49, -0.345, 3.71)],
        ellipse(lambda t: 0.157 * (1 - t) ** 0.75 + 0.003, lambda t: 0.133 * (1 - t) ** 0.82 + 0.003),
        10,
        10,
        (0, -1, 0),
    )
    left.append(rigid(horn, "head"))
    crown = claw("crown", "horn", (0.2, -0.22, 2.96), (0.25, 0.55, 1), 0.36, 0.09, (0, 1, 0))
    left.append(rigid(crown, "head"))
    out = parts + left + [mirror(p, p.name + ".R") for p in left]
    out.append(rigid(claw("crown_mid", "horn", (0, -0.12, 2.92), (0, 0.7, 1), 0.38, 0.09, (0, 1, 0)), "head"))
    # The mane: flame-shaped locks from the brow up and back between the horns, yellow at the root, orange at the tip.
    for i, (x, y, z, d, length) in enumerate(
        (
            (0.0, -0.85, 2.91, (0, 0.34, 1), 0.425),
            (0.12, -0.685, 3.0, (0.38, 0.76, 1), 0.52),
            (-0.12, -0.685, 3.0, (-0.38, 0.76, 1), 0.52),
            (0.0, -0.65, 3.025, (0, 0.5, 1), 0.68),
            (0.0, -0.36, 3.025, (0, 0.86, 1), 0.49),
        )
    ):
        lock = loft(
            f"mane{i}",
            "mane",
            [
                Vector((x, y, z)),
                Vector((x, y, z)) + Vector(d).normalized() * length * 0.5 + Vector((0, 0.06, 0)),
                Vector((x, y, z)) + Vector(d).normalized() * length + Vector((0, 0.2, -0.04)),
            ],
            ellipse(lambda t: 0.139 * (1 - t**1.6) + 0.003, lambda t: 0.156 * (1 - t) ** 0.88 + 0.003),
            8,
            6,
            (0, -1, 0),
        )
        out.append(rigid(lock, "head"))
    for p in out:
        p.verts = [enlarge(v) for v in p.verts]
    return out


def torso_parts() -> list[Part]:
    """Pelvis, belly, chest and the hump behind the neck in one loft, leaning forward over the deck."""
    path = [(0, 0.62, 1.0), (0, 0.52, 1.34), (0, 0.34, 1.74), (0, 0.1, 2.12), (0, -0.16, 2.4), (0, -0.4, 2.56)]
    rx = [(0, 0.4), (0.12, 0.66), (0.4, 0.8), (0.66, 0.9), (0.86, 0.64), (1, 0.38)]
    front = [(0, 0.36), (0.12, 0.56), (0.4, 0.66), (0.66, 0.56), (0.86, 0.4), (1, 0.3)]
    back = [(0, 0.36), (0.12, 0.5), (0.4, 0.58), (0.66, 0.68), (0.86, 0.5), (1, 0.34)]
    body = loft("torso", "torso", path, ellipse(lambda t: curve(rx, t), lambda t: curve(front, t), lambda t: curve(back, t)), 24, 16, (0, -1, 0))
    along(body, [("hips", 0), ("chest", 0.42), ("neck", 0.86)], 0.08)
    parts = [body]
    # A row of red spines down the middle of the back.
    for i, (y, z, size) in enumerate(((0.235, 2.6, 1.05), (0.52, 2.33, 1), (0.73, 2.01, 0.88), (0.88, 1.68, 0.73))):
        spine = loft(
            f"spine{i}",
            "horn",
            [(0, y, z), (0, y + 0.22 * size, z + 0.13 * size), (0, y + 0.38 * size, z + 0.38 * size)],
            ellipse(lambda t, size=size: size * (0.128 * (1 - t**1.25) + 0.003), lambda t, size=size: size * (0.16 * (1 - t) + 0.003)),
            8,
            4,
        )
        parts.append(rigid(spine, "chest" if i < 2 else "hips"))
    return parts


def tail_parts() -> list[Part]:
    path = [Vector(p) + Vector((x, y, 0)) for p, (x, y) in zip(J["tail"], ((0, 0), (-0.06, 0), (-0.08, 0.06), (-0.035, 0.085), (0.07, 0.105)), strict=True)]
    path.append(path[-1] + Vector((0.19, 0.095, -0.12)))
    tail = loft(
        "tail", "tail", path, ellipse(lambda v: 0.225 * (1 - v) ** 0.68 + 0.004, lambda v: 0.196 * (1 - v) ** 0.62 + 0.004), 12, 16, (0, 0, 1), seam=math.pi / 2
    )
    along(tail, [("tail1", 0), ("tail2", 0.24), ("tail3", 0.46), ("tail4", 0.7)], 0.06)
    return [tail]


def arm_parts() -> list[Part]:
    shoulder = loft(
        "shoulder",
        "shoulder",
        [(0.49, 0.09, 2.2), (0.89, 0.14, 2.235), (1.24, 0.1, 2.16), (1.49, -0.035, 2.04), (1.65, -0.16, 1.93)],
        ellipse(
            lambda t: curve([(0, 0.25), (0.27, 0.54), (0.55, 0.61), (0.8, 0.49), (1, 0.19)], t),
            lambda t: curve([(0, 0.17), (0.35, 0.44), (0.62, 0.50), (0.83, 0.39), (1, 0.13)], t),
            lambda t: curve([(0, 0.23), (0.35, 0.46), (0.67, 0.5), (1, 0.18)], t),
        ),
        18,
        10,
    )
    rigid(shoulder, "arm.L")
    arm = loft(
        "arm",
        "arm",
        [J["shoulder"], (1.34, -0.16, 1.9), J["elbow"], (1.04, -0.86, 1.6), J["wrist"]],
        ellipse(lambda t: curve([(0, 0.44), (0.45, 0.34), (0.62, 0.37), (1, 0.25)], t), lambda t: curve([(0, 0.44), (0.45, 0.34), (0.62, 0.37), (1, 0.25)], t)),
        12,
        12,
        (0, 0, 1),
    )
    along(arm, [("arm.L", 0), ("forearm.L", 0.5)], 0.1)
    hand = ellipsoid("hand", "arm", (0.53, -1.28, 1.56), (0.2, 0.22, 0.18), axis=(0, -1, -0.2), around=12, along=7)
    rigid(hand, "hand.L")
    parts = [shoulder, arm, hand]
    for i, x in enumerate((-0.13, 0.0, 0.13)):
        c = claw(f"hand_claw{i}", "claw", (0.53 + x, -1.4, 1.58), (x * 0.6, -0.55, -1), 0.26, 0.075, (0, 1, -0.2))
        parts.append(rigid(c, "hand.L"))
    thumb = claw("thumb_claw", "claw", (0.38, -1.3, 1.5), (-0.6, -0.6, -0.5), 0.2, 0.065, (0, 1, 0))
    parts.append(rigid(thumb, "hand.L"))
    return parts + [mirror(p, p.name + ".R") for p in parts]


def leg_parts() -> list[Part]:
    """He squats on the deck like a frog: knees out to the sides, clawed feet on the front of the hull."""
    leg = loft(
        "leg",
        "leg",
        [J["hip"], (0.74, 0.12, 1.32), J["knee"], (0.8, -0.56, 1.22), J["ankle"]],
        ellipse(lambda t: curve([(0, 0.4), (0.5, 0.32), (1, 0.2)], t), lambda t: curve([(0, 0.4), (0.5, 0.32), (1, 0.2)], t)),
        10,
        10,
        (0, 0, 1),
    )
    along(leg, [("thigh.L", 0), ("shin.L", 0.5)], 0.1)
    foot = ellipsoid("foot", "leg", (0.64, -0.98, 1.06), (0.24, 0.2, 0.12), axis=(0, -1, -0.1), around=10, along=6)
    rigid(foot, "foot.L")
    parts = [leg, foot]
    for i, x in enumerate((-0.12, 0.0, 0.12)):
        c = claw(f"toe_claw{i}", "claw", (0.64 + x, -1.16, 1.06), (x * 0.5, -1, -0.45), 0.2, 0.07, (0, 0, -1))
        parts.append(rigid(c, "foot.L"))
    return parts + [mirror(p, p.name + ".R") for p in parts]


# The Behemo-Buggy 99.


def track_point(a: float) -> Vector:
    """A point on the left track's outline in the (y, z) plane, at ring angle a measured from the front."""
    c, s = math.cos(a), math.sin(a)
    y = -math.copysign(abs(c) ** (2 / TRACK_POWER), c) * TRACK_HALF_LENGTH
    z = TRACK_Z + math.copysign(abs(s) ** (2 / TRACK_POWER), s) * TRACK_HALF_HEIGHT
    return Vector((0, y, z))


BELT_SEGMENTS = 44


def track_shoe(name: str, centre: Vector, normal: Vector, half_span: float, half_length: float, depth: float, bone: str) -> Part:
    axis = Vector((half_span, 0, 0))
    shoe = flat(loft(name, "pad", [centre - axis, centre + axis], superellipse(lambda t: half_length, lambda t: depth, 4), 6, 1, up_hint=normal, seam=0), 6)
    shoe.outline = False
    return rigid(shoe, bone)


def end_pads() -> list[Part]:
    rim = [track_point(-math.pi / 2 - math.tau * i / BELT_SEGMENTS) for i in range(BELT_SEGMENTS // 2 + 1)]
    parts = []
    distance = 0.0
    station = PAD_RUN + PAD_PITCH
    for start, end in zip(rim, rim[1:], strict=False):
        span = (end - start).length
        tangent = (end - start).normalized()
        while station < distance + span:
            p = start.lerp(end, (station - distance) / span)
            if p.z > TRACK_Z and p.y < 1.08:
                return parts
            for sign in (-1, 1):
                normal = Vector((0, sign * tangent.z, -tangent.y))
                centre = Vector((TRACK_X, sign * p.y, p.z)) + normal * 0.009
                parts.append(track_shoe(f"end_pad{len(parts)}", centre, normal, TRACK_WIDTH / 2 + 0.009, 0.062, 0.028, "tank"))
            station += PAD_PITCH
        distance += span
    return parts


def track_parts() -> list[Part]:
    """The belt, its two side faces, the road wheel hubs and the pads that slide along the bottom run."""
    inner, outer = TRACK_X - TRACK_WIDTH / 2, TRACK_X + TRACK_WIDTH / 2
    belt = loft(
        "track",
        "track",
        [(inner, 0, TRACK_Z), (outer, 0, TRACK_Z)],
        superellipse(lambda t: TRACK_HALF_LENGTH, lambda t: TRACK_HALF_HEIGHT, TRACK_POWER),
        BELT_SEGMENTS,
        1,
        caps=(False, False),
    )
    belt.outline = True
    parts = [rigid(belt, "tank"), *end_pads()]
    for name, ring in (("track_side", belt.verts[BELT_SEGMENTS:][::-1]), ("track_side_in", belt.verts[:BELT_SEGMENTS])):
        coords = [(0.5 + p.y / (2 * TRACK_HALF_LENGTH), 0.5 + (p.z - TRACK_Z) / (2 * TRACK_HALF_HEIGHT)) for p in ring]
        wall = Part(name, "track_side", ring, [tuple(range(len(ring)))], [coords], params=coords, outline=False, closed=False)
        parts.append(rigid(wall, "tank"))
    for i, y in enumerate(ROAD_WHEELS):
        hub = lathe(
            f"wheel{i + 1}",
            "wheel",
            (outer, y, TRACK_Z - 0.02),
            (1, 0, 0),
            [(-0.018, WHEEL_RADIUS), (0.015, WHEEL_RADIUS), (0.036, 0.155), (0.03, 0.082), (0.057, 0.066), (0.057, 0)],
            10,
        )
        hub.outline = False
        parts.append(rigid(hub, f"wheel{i + 1}.L"))
    count = round(2 * PAD_RUN / PAD_PITCH)
    for i in range(-1, count):
        y = -PAD_RUN + PAD_PITCH * (i + 0.5)
        z = TRACK_Z - TRACK_HALF_HEIGHT * 0.985
        parts.append(track_shoe(f"pad{i}", Vector((TRACK_X, y, z)), Vector((0, 0, -1)), TRACK_WIDTH / 2 + 0.02, 0.055, 0.035, "pads.L"))
    return parts


def hull_parts() -> list[Part]:
    """Hull, deck, mint fenders over the tracks with headlights, the grille, exhausts and the control levers."""
    hull = loft(
        "hull",
        "hull",
        [(0, 1.3, 0.62), (0, 0.6, 0.62), (0, -0.6, 0.62), (0, -1.32, 0.62)],
        superellipse(lambda t: 0.72, lambda t: 0.33, 6.0),
        20,
        3,
        (0, 0, 1),
    )
    hull = flat(hull, 20)
    for i, (face, uv) in enumerate(zip(hull.faces, hull.uvs, strict=True)):
        if all(v == 0 for _, v in uv):
            hull.uvs[i] = [(0.5 + hull.verts[j].x / 1.44, 0.15 + 0.30 * (hull.verts[j].z - 0.62) / 0.66) for j in face]
        else:
            hull.uvs[i] = [(u, 0.34 + 0.66 * v) for u, v in uv]
    parts = [rigid(hull, "tank")]
    grille = box("grille", "grille", (0, -1.28, 0.67), (0, -1.36, 0.67), 0.763, 0.35, 5.5, 20)
    grille.uvs = [[(0.5 + grille.verts[i].x / 1.526, 0.5 + (grille.verts[i].z - 0.67) / 0.7) for i in face] for face in grille.faces]
    grille.outline = False
    parts.append(rigid(grille, "tank"))
    left: list[Part] = []
    fender = box("fender", "fender", (0, 0, 0), (0, -1, 0), 1, 1, 5.5, 16, 5)
    sections = [
        (1.18, 1.04, 0.256, 0.146),
        (1.08, 1.041, 0.29, 0.204),
        (0.79, 1.045, 0.3, 0.223),
        (-0.96, 1.045, 0.3, 0.225),
        (-1.33, 1.022, 0.297, 0.225),
        (-1.425, 1.014, 0.269, 0.19),
    ]
    for p, (_, v) in zip(fender.verts, fender.params, strict=True):
        y, z, width, height = sections[round(v * (len(sections) - 1))]
        p.x, p.y, p.z = TRACK_X + p.x * width, y, z + p.z * height
    fender.uvs = [
        [(u, (sections[0][0] - fender.verts[i].y) / (sections[0][0] - sections[-1][0])) for (u, _), i in zip(uv, face, strict=True)]
        for uv, face in zip(fender.uvs, fender.faces, strict=True)
    ]
    left.append(rigid(fender, "tank"))
    lamp = lathe(
        "lamp",
        "lamp",
        (TRACK_X, -1.416, 1.047),
        (0, -1, 0),
        [(0, 0.139), (0.027, 0.139), (0.034, 0.118), (0.03, 0.103), (0.055, 0.086), (0.067, 0.051), (0.07, 0)],
        12,
    )
    lamp.outline = False
    left.append(rigid(lamp, "tank"))
    pipe = lathe(
        "exhaust",
        "exhaust",
        (0.42, 1.26, 0.72),
        (0, 1, 0.24),
        [(0, 0.094), (0.097, 0.09), (0.107, 0.101), (0.158, 0.101), (0.162, 0.068), (0.085, 0.062), (0.08, 0)],
        10,
    )
    left.append(rigid(pipe, "tank"))
    shaft = LEVER_KNOB - LEVER_BASE
    rod = lathe(
        "lever",
        "metal",
        LEVER_BASE,
        shaft,
        [(0, 0.052), (0.11, 0.052), (0.134, 0.035), (shaft.length - 0.074, 0.035), (shaft.length - 0.063, 0.048), (shaft.length, 0.048)],
        8,
    )
    knob = ellipsoid("knob", "knob", LEVER_KNOB + Vector((0, 0, 0.06)), (0.11, 0.11, 0.11), axis=(0, 0, 1), around=8, along=5, up_hint=(0, -1, 0))
    socket = ellipsoid("socket", "metal", LEVER_BASE, (0.07, 0.12, 0.12), axis=(0, 0, 1), around=8, along=3, up_hint=(0, -1, 0))
    for p in (rod, knob, socket):
        left.append(rigid(p, "lever.L"))
    left += track_parts()
    return parts + left + [mirror(p, p.name + ".R") for p in left]


def parts(spec: dict[str, BoneSpec]) -> list[Part]:
    del spec
    return head_parts() + torso_parts() + tail_parts() + arm_parts() + leg_parts() + hull_parts()
