"""Goblin in the Gob-Cart H4, after the PS1 Chocobo Racing (1999) in-game model and the official model sheet.

A tan goblin sitting in a wooden mine cart: a big round head under a red-orange helmet whose thick rim frowns down
over big round eyes, a big round nose, long pointed ears, a magenta-violet mane spilling over his back, a green band
round his chest, thin arms with a bandaged left hand and a bracelet on the right wrist, and a wooden club in his right
fist. The cart is an open box of light planks with riveted iron corner posts, four big wooden disc wheels outside it, a
drum with a crank bar inside the front wall and a lantern hanging from the front.

One armature carries Goblin and the cart. The wheels, the front wheels' steering and the lantern have bones that the
game turns in code; the clips never key them. The rest pose is the riding pose, so his fists sit on the crank bar.
Units are game metres; armature space has +X left, -Y forward, +Z up.
"""

from __future__ import annotations

import math

from mathutils import Vector

from pipeline.geometry import Part, box, ellipse, ellipsoid, lathe, loft, mirror, smoothstep, spline
from pipeline.scene import BoneSpec
from pipeline.weights import along, rigid

from .woodwork import boards, corner_post

# The Gob-Cart H4.

FLOOR, RIM = 0.55, 1.45
"""Bottom of the box and top of its walls."""
HALF_WIDTH, FRONT, BACK = 0.86, -1.2, 1.2
"""The box's outer walls."""
WALL = 0.08
POST = 0.08
"""Half width of the iron corner posts."""
WHEEL_RADIUS, WHEEL_WIDTH, WHEEL_X, AXLE_Y, AXLE_Z = 0.5, 0.3, 1.2, 0.78, 0.5
"""All four wheels are alike: centres at (+-WHEEL_X, +-AXLE_Y, AXLE_Z)."""
WHEEL_PROFILE = [
    (-WHEEL_WIDTH / 2 - 0.1, 0.0),
    (-WHEEL_WIDTH / 2 - 0.1, 0.1),
    (-WHEEL_WIDTH / 2 - 0.06, 0.08),
    (-WHEEL_WIDTH / 2 - 0.06, 0.15),
    (-WHEEL_WIDTH / 2 - 0.01, 0.16),
    (-WHEEL_WIDTH / 2, 0.22),
    (-WHEEL_WIDTH / 2, WHEEL_RADIUS - 0.06),
    (-WHEEL_WIDTH / 2 + 0.04, WHEEL_RADIUS),
    (WHEEL_WIDTH / 2 - 0.04, WHEEL_RADIUS),
    (WHEEL_WIDTH / 2, WHEEL_RADIUS - 0.06),
    (WHEEL_WIDTH / 2, 0.22),
    (WHEEL_WIDTH / 2 + 0.01, 0.16),
    (WHEEL_WIDTH / 2 + 0.06, 0.15),
    (WHEEL_WIDTH / 2 + 0.06, 0.08),
    (WHEEL_WIDTH / 2 + 0.1, 0.1),
    (WHEEL_WIDTH / 2 + 0.1, 0.0),
]
"""(offset along the axle, radius) from the outer axle cap of one side to the other: cap, hub boss, face, tread."""
DRUM_Y, DRUM_Z, DRUM_RADIUS = -0.86, 1.22, 0.2
BAR_Y, BAR_Z = -0.84, 1.52
"""The crank bar spans the box above the drum; Goblin's fists hold it."""
HOOK = Vector((0, FRONT - WALL / 2, RIM - 0.02))
LANTERN_TOP = Vector((0, FRONT - 0.2, RIM - 0.06))
"""The lantern hangs from a hook on the front wall's rim and swings about its top."""

# Goblin.

HEAD_CENTRE = Vector((0, 0.02, 2.34))
HEAD_BOTTOM, HEAD_TOP = 1.86, 2.84
HEAD_WIDTH = ((0, 0.06), (0.1, 0.3), (0.3, 0.42), (0.55, 0.46), (0.78, 0.42), (0.93, 0.26), (1, 0.05))
HEAD_DEPTH = ((0, 0.06), (0.1, 0.3), (0.3, 0.41), (0.55, 0.44), (0.78, 0.4), (0.93, 0.25), (1, 0.05))
"""Half width and half depth of the skull along its height: a round head, a little narrower at the jaw."""
HELMET_LIFT, HELMET_TOP, HELMET_BOX = 0.085, 3.28, 5.0
"""The helmet stands off the skull and rises to a broad crown well above it, as tall as the mane is wide, so it reads as
the original's boxy dome from the chase camera. A higher `HELMET_BOX` gives squarer shoulders."""
BRIM = ((0, 0.52), (0.38, 0.66), (0.7, 0.6), (1.1, 0.46), (1.7, 0.44), (2.4, 0.38), (math.pi, 0.34))
"""Height (as head t) of the helmet's lower edge by angle from the front: it dips to a V between the eyes, lifts over
them like a frown, runs over the ears and comes down low over the mane at the back."""
EYE_ANGLE, EYE_T = 0.43, 0.38
"""The eyes sit either side of the front, just under the brim, which covers their tops."""
NOSE = Vector((0, -0.5, 2.13))
MOUTH = Vector((0, -0.38, 1.96))
BODY_BOTTOM, BODY_TOP, BODY_Y = 0.7, 2.0, 0.12
BODY_WIDTH = ((0, 0.24), (0.3, 0.33), (0.62, 0.34), (0.82, 0.3), (1, 0.12))
BODY_DEPTH = ((0, 0.22), (0.3, 0.28), (0.62, 0.28), (0.82, 0.25), (1, 0.12))
BAND_Z = (1.42, 1.62)
"""The green band round his chest, just showing above the cart's rim."""
SHOULDER, ELBOW, FIST = Vector((0.3, 0.1, 1.74)), Vector((0.5, -0.24, 1.5)), Vector((0.36, BAR_Y, BAR_Z + 0.06))
CLUB_DIRECTION, CLUB_LENGTH = Vector((-0.45, -0.35, 1)).normalized(), 0.7
"""The club rises from his right fist, leaning out and forward, as he holds it in the model sheet."""
EAR_PATH = (Vector((0.4, 0.08, 2.32)), Vector((0.66, 0.18, 2.5)), Vector((0.9, 0.3, 2.8)))
HAIR_TOP, HAIR_BOTTOM = 2.28, 1.36


def m(p: Vector, s: int) -> tuple[float, float, float]:
    return (p.x * s, p.y, p.z)


def skeleton() -> dict[str, BoneSpec]:
    bones: dict[str, BoneSpec] = {
        "root": ((0, 0, 0), (0, -0.4, 0), None),
        "cart": ((0, 0, FLOOR), (0, -0.5, FLOOR), "root"),
        "wheel_rear": ((0, AXLE_Y, AXLE_Z), (0, AXLE_Y - 0.15, AXLE_Z), "cart"),
        # The lantern bone points down from the hook, so a swing is a turn about its top.
        "lantern": (tuple(LANTERN_TOP), tuple(LANTERN_TOP - Vector((0, 0, 0.3))), "cart"),
        "hips": ((0, BODY_Y, 0.85), (0, BODY_Y, 1.4), "cart"),
        "chest": ((0, BODY_Y, 1.4), (0, BODY_Y, 1.95), "hips"),
        # The head stands upright and pivots in its middle, so turns are yaw and portraits centre on the face.
        "head": (tuple(HEAD_CENTRE), tuple(HEAD_CENTRE + Vector((0, 0, 0.5))), "chest"),
        "mouth": (tuple(MOUTH), tuple(MOUTH + Vector((0, -0.12, 0))), "head"),
        "hair": ((0, 0.42, HAIR_TOP - 0.1), (0, 0.5, HAIR_BOTTOM), "head"),
        "club": (m(FIST, -1), tuple(Vector(m(FIST, -1)) + CLUB_DIRECTION * CLUB_LENGTH), "forearm.R"),
    }
    for s, side in ((1, "L"), (-1, "R")):
        centre, look = eye(s)
        bones |= {
            f"steer.{side}": ((s * WHEEL_X, -AXLE_Y, AXLE_Z), (s * WHEEL_X, -AXLE_Y, AXLE_Z + 0.3), "cart"),
            f"wheel_front.{side}": ((s * WHEEL_X, -AXLE_Y, AXLE_Z), (s * WHEEL_X, -AXLE_Y - 0.15, AXLE_Z), f"steer.{side}"),
            f"eye.{side}": (tuple(centre), tuple(centre + look * 0.15), "head"),
            f"ear.{side}": (m(EAR_PATH[0], s), m(EAR_PATH[-1], s), "head"),
            f"arm.{side}": (m(SHOULDER, s), m(ELBOW, s), "chest"),
            f"forearm.{side}": (m(ELBOW, s), m(FIST, s), f"arm.{side}"),
        }
    return bones


# Shapes.


def head_point(t: float, a: float, lift: float = 0.0) -> Vector:
    """A point on the skull at height t (0 chin, 1 crown) and ring angle a (0 left, pi / 2 front), pushed out by `lift`."""
    rx, ry = spline(HEAD_WIDTH, t), spline(HEAD_DEPTH, t)
    p = Vector((rx * math.cos(a), HEAD_CENTRE.y - ry * math.sin(a), HEAD_BOTTOM + (HEAD_TOP - HEAD_BOTTOM) * t))
    return p + (p - HEAD_CENTRE).normalized() * lift


def from_front(a: float) -> float:
    """Angle between ring angle a and straight ahead, 0 to pi."""
    return abs((a - math.pi / 2 + math.pi) % (2 * math.pi) - math.pi)


def brim_t(a: float) -> float:
    return spline(BRIM, from_front(a))


def eye(s: int) -> tuple[Vector, Vector]:
    """Centre of one eye, sunk a little into the face, and the direction it looks (s = 1 left, -1 right)."""
    a = math.pi / 2 - s * EYE_ANGLE
    p = head_point(EYE_T, a)
    out = (p - Vector((0, HEAD_CENTRE.y, p.z))).normalized()
    look = (out + Vector((0, -1.6, 0))).normalized()
    return p + out * 0.08 + Vector((0, -0.1, 0.02)), look


def helmet_edge(a: float) -> Vector:
    edge = head_point(brim_t(a), a, HELMET_LIFT)
    brow = max(0.0, math.sin(a)) ** 2
    edge.y -= 0.18 * brow
    edge.z -= 0.028 * brow
    return edge


def shell(around: int, along: int) -> Part:
    """The helmet: a tall, boxy dome standing `lift` off the skull. It rises from a lower edge on the skull that varies
    with the ring angle, swells out to straight sides as wide as the head, and rounds over into a broad, flat crown."""
    seam = -math.pi / 2
    width, depth = spline(HEAD_WIDTH, 0.55) + HELMET_LIFT, spline(HEAD_DEPTH, 0.55) + HELMET_LIFT
    verts: list[Vector] = []
    params: list[tuple[float, float]] = []
    for i in range(along + 1):
        s = 0.995 * (1 - (1 - i / along) ** 1.4)
        for j in range(around):
            a = seam + 2 * math.pi * j / around
            edge = helmet_edge(a)
            x, y = math.cos(a), math.sin(a)
            corner = (abs(x) ** 3.4 + abs(y) ** 3.4) ** (-1 / 3.4)
            side = Vector((width * x * corner, HEAD_CENTRE.y - depth * y * corner - 0.045, 0))
            flank = edge.lerp(side + Vector((0, 0, edge.z)), smoothstep(0, 0.35, s))
            taper = (1 - s**HELMET_BOX) ** (1 / HELMET_BOX)
            centre = Vector((0, HEAD_CENTRE.y, 0))
            p = centre + (Vector((flank.x, flank.y, 0)) - centre) * taper
            verts.append(Vector((p.x, p.y, edge.z + (HELMET_TOP - edge.z) * s)))
            params.append((j / around, 0.93 * i / along))
    verts.append(Vector((0, HEAD_CENTRE.y, HELMET_TOP)))
    params.append((0.5, 1.0))
    pole = len(verts) - 1
    faces: list[tuple[int, ...]] = []
    uvs: list[list[tuple[float, float]]] = []
    for i in range(along):
        for j in range(around):
            a, b = i * around + j, i * around + (j + 1) % around
            faces.append((a, b, b + around, a + around))
            u0, u1, v0, v1 = j / around, (j + 1) / around, 0.93 * i / along, 0.93 * (i + 1) / along
            uvs.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    for j in range(around):
        a, b = along * around + j, along * around + (j + 1) % around
        faces.append((a, b, pole))
        uvs.append([(j / around, 0.93), ((j + 1) / around, 0.93), ((j + 0.5) / around, 1.0)])
    return Part("helmet", "helmet", verts, faces, uvs, params=params)


# Goblin.


def head_parts() -> list[Part]:
    """Skull, helmet with its rolled rim, nose, mouth, eyes and ears."""
    skull = loft(
        "head",
        "skin",
        [(0, HEAD_CENTRE.y, HEAD_BOTTOM), (0, HEAD_CENTRE.y, HEAD_TOP)],
        lambda t, a: (spline(HEAD_WIDTH, t) * math.cos(a), spline(HEAD_DEPTH, t) * math.sin(a)),
        24,
        14,
        (0, -1, 0),
    )
    helmet = shell(36, 12)
    ring = [helmet_edge(a) for a in (-math.pi / 2 + 2 * math.pi * k / 48 for k in range(49))]
    rim = loft("helmet_rim", "rim", ring, ellipse(lambda t: 0.082, lambda t: 0.069), 8, 48, (0, 0, 1), caps=(False, False))
    nose = ellipsoid("nose", "nose", NOSE, (0.27, 0.23, 0.22), axis=(0, -1, -0.25), around=18, along=12)
    mouth = loft(
        "mouth",
        "mouth",
        [(-0.185, -0.311, 1.98), (-0.06, -0.383, 1.933), (0.102, -0.365, 1.941), (0.22, -0.305, 1.984), (0.271, -0.28, 2.022)],
        ellipse(lambda t: 0.013, lambda t: 0.004 + 0.015 * math.sin(t * math.pi)),
        8,
        12,
    )
    mouth.outline = False
    parts = [rigid(skull, "head"), rigid(helmet, "head"), rigid(rim, "head"), rigid(nose, "head"), rigid(mouth, "mouth")]
    left = [eyeball(), rigid(ear(), "ear.L")]
    return parts + left + [mirror(p, p.name + ".R") for p in left]


def eyeball() -> Part:
    centre, look = eye(1)
    width, height = 0.236, 0.239
    ball = ellipsoid("eye", "eye", centre, (0.155, width, height), axis=look, around=16, along=8)
    side = look.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(look)
    uv = [(0.5 + 0.5 * (p - centre).dot(side) / width, 0.5 + 0.5 * (p - centre).dot(up) / height) for p in ball.verts]
    ball.uvs = [[uv[i] for i in face] if any(ball.params[i][1] > 0.5 for i in face) else [(0.0, 0.0)] * len(face) for face in ball.faces]
    return rigid(ball, "eye.L")


def ear_section(t: float, a: float) -> tuple[float, float]:
    width = spline(((0, 0.092), (0.28, 0.175), (0.54, 0.143), (0.8, 0.072), (1, 0.005)), t)
    front = math.sin(a)
    depth = width * (0.42 * front - 0.53 * max(0, front) ** 5)
    return width * math.cos(a), depth


def ear() -> Part:
    """A long flat pointed ear sticking out sideways and up from under the helmet, its flat to the front."""
    return loft(
        "ear",
        "ear",
        [EAR_PATH[0], EAR_PATH[1] + Vector((0, -0.04, 0.01)), EAR_PATH[-1] + Vector((0.055, 0, 0.015))],
        ear_section,
        16,
        10,
        (0, -1, 0),
    )


def hair_parts() -> list[Part]:
    """The mane: a round mass over the upper back, wider at the bottom, with broad locks spilling over it from under the
    back of the helmet down to the cart's rim."""
    mass = ellipsoid("hair_mass", "hair", (0, 0.36, 1.76), (0.44, 0.4, 0.4), axis=(0, 0, -1), around=14, along=8, up_hint=(0, 1, 0))
    along(mass, [("head", 0), ("hair", 0.3)], 0.2)
    locks = []
    for i, (angle, drop) in enumerate(((0.0, 0.0), (0.4, 0.02), (0.8, 0.06), (1.18, 0.14))):
        a = -math.pi / 2 + angle
        root = head_point(brim_t(a) + 0.03, a, -0.09)
        out = Vector((math.cos(a), -math.sin(a), 0))
        mid = root + out * 0.25 + Vector((0, 0.13, -0.33 - drop))
        fall = Vector((0.53 * math.sin(angle), 0.49 + 0.27 * math.cos(angle), HAIR_BOTTOM + drop + 0.13))
        tip = fall + Vector((0.13 * math.sin(angle), 0.09 - 0.06 * math.cos(angle), -0.19 + drop * 0.4))
        lock = loft(
            f"lock{i}",
            "hair",
            [root, mid, fall, tip],
            ellipse(lambda t: spline(((0, 0.135), (0.35, 0.235), (0.7, 0.152), (1, 0.007)), t), lambda t: 0.11 * (1 - t**2) + 0.007),
            10,
            9,
            out,
        )
        along(lock, [("head", 0), ("hair", 0.3)], 0.15)
        locks.append(lock)
    return [mass, locks[0]] + locks[1:] + [mirror(p, p.name + ".R") for p in locks[1:]]


def body_parts() -> list[Part]:
    """Torso with the chest band, thin arms with fists, the bandage, the bracelet and the club."""
    body = loft(
        "body",
        "body",
        [(0, BODY_Y, BODY_BOTTOM), (0, BODY_Y, BODY_TOP)],
        lambda t, a: (spline(BODY_WIDTH, t) * math.cos(a), spline(BODY_DEPTH, t) * math.sin(a)),
        16,
        10,
        (0, -1, 0),
    )
    along(body, [("hips", 0), ("chest", 0.5)], 0.12)
    arm = loft(
        "arm",
        "skin",
        [SHOULDER, SHOULDER.lerp(ELBOW, 0.5), ELBOW, ELBOW.lerp(FIST, 0.5), FIST],
        ellipse(lambda t: 0.085 - 0.02 * t, lambda t: 0.085 - 0.02 * t),
        10,
        10,
        (0, 0, 1),
    )
    along(arm, [("arm.L", 0), ("forearm.L", 0.5)], 0.1)
    # The left fist is wrapped in a bandage; the right one holds the club.
    bandage = ellipsoid("bandage", "bandage", FIST + Vector((0, -0.02, 0)), (0.11, 0.1, 0.1), axis=(0, -1, 0), around=12, along=8)
    fist = ellipsoid("fist", "skin", Vector(m(FIST, -1)) + Vector((0, -0.02, 0)), (0.11, 0.1, 0.1), axis=(0, -1, 0), around=12, along=8)
    wrist = ELBOW.lerp(FIST, 0.78)
    cuff = lathe(
        "bracelet", "metal", Vector(m(wrist, -1)), Vector(m(FIST, -1)) - Vector(m(ELBOW, -1)), [(-0.04, 0.0), (-0.04, 0.085), (0.04, 0.085), (0.04, 0.0)], 12
    )
    wrap = lathe(
        "wrist_wrap",
        "bandage",
        ELBOW.lerp(FIST, 0.85),
        FIST - ELBOW,
        [(-0.066, 0.064), (-0.062, 0.083), (-0.016, 0.078), (-0.012, 0.085), (0.059, 0.084), (0.065, 0.07)],
        12,
    )
    thumbs = [
        rigid(
            ellipsoid(
                f"thumb_{side}",
                skin,
                Vector(m(FIST, sign)) + Vector((-0.068 * sign, -0.065, 0.031)),
                (0.065, 0.039, 0.041),
                axis=(-0.6 * sign, 0.8, -0.24),
                around=8,
                along=4,
            ),
            f"forearm.{side}",
        )
        for sign, side, skin in ((1, "L", "bandage"), (-1, "R", "skin"))
    ]
    return [
        body,
        arm,
        mirror(arm, "arm.R"),
        *thumbs,
        rigid(wrap, "forearm.L"),
        rigid(bandage, "forearm.L"),
        rigid(fist, "forearm.R"),
        rigid(cuff, "forearm.R"),
        *club(),
    ]


def club() -> list[Part]:
    """A wooden club in the right fist: a thin handle swelling to a knobbly head."""
    base = Vector(m(FIST, -1)) - CLUB_DIRECTION * 0.12
    points = [base + CLUB_DIRECTION * CLUB_LENGTH * k for k in (0, 0.35, 0.7, 1)]
    points[2] += Vector((-0.025, 0.015, 0))
    club_width = ((0, 0.06), (0.12, 0.048), (0.38, 0.052), (0.69, 0.109), (0.88, 0.146), (1, 0.107))
    shaft = loft(
        "club",
        "club",
        points,
        ellipse(lambda t: spline(club_width, t), lambda t: spline(club_width, t) * 0.93),
        12,
        10,
        (1, 0, 0),
    )
    knots = [
        ellipsoid(
            f"club_knot{i}", "club", base + CLUB_DIRECTION * CLUB_LENGTH * k + offset, (0.05, 0.05, 0.05), axis=(0, 0, 1), around=8, along=4, up_hint=(1, 0, 0)
        )
        for i, (k, offset) in enumerate(((0.82, Vector((0.09, -0.04, 0))), (0.72, Vector((-0.07, 0.07, 0))), (0.93, Vector((0, -0.09, 0.02)))))
    ]
    return [rigid(p, "club") for p in (shaft, *knots)]


# The Gob-Cart H4.


def wheel(name: str, centre: Vector, bone: str) -> list[Part]:
    """A wooden disc wheel: a rounded tread, flat faces with a raised hub boss and an iron axle cap on each side."""
    return [rigid(lathe(name, "wheel", centre, Vector((1, 0, 0)), WHEEL_PROFILE, 20), bone)]


def cart_parts() -> list[Part]:
    """Plank walls and floor, iron corner posts, axles, the drum and crank bar, the hitch, wheels and lantern."""
    end_x = HALF_WIDTH - WALL / 2
    front_y, back_y = FRONT + WALL / 2, BACK - WALL / 2
    back = boards("back", Vector((HALF_WIDTH, back_y, 0)), Vector((-HALF_WIDTH, back_y, 0)), WALL, FLOOR, RIM)
    front = boards("front", Vector((-HALF_WIDTH, front_y, 0)), Vector((HALF_WIDTH, front_y, 0)), WALL, FLOOR, RIM)
    side = boards("side", Vector((end_x, FRONT, 0)), Vector((end_x, BACK, 0)), WALL, FLOOR, RIM)
    floor = box("floor", "axle", (0, FRONT, FLOOR + 0.05), (0, BACK, FLOOR + 0.05), HALF_WIDTH - 0.02, 0.05, around=12)
    sides = side + corner_post(HALF_WIDTH, BACK, POST, FLOOR, RIM) + corner_post(HALF_WIDTH, FRONT, POST, FLOOR, RIM)
    axles = [
        box(f"axle{i}", "axle", (WHEEL_X - 0.1, y, AXLE_Z), (-WHEEL_X + 0.1, y, AXLE_Z), 0.07, 0.07, power=3, along=2) for i, y in enumerate((AXLE_Y, -AXLE_Y))
    ]
    drum = lathe(
        "drum",
        "drum",
        Vector((0, DRUM_Y, DRUM_Z)),
        Vector((1, 0, 0)),
        [(-0.62, 0.0), (-0.62, 0.12), (-0.56, 0.13), (-0.54, DRUM_RADIUS), (0.54, DRUM_RADIUS), (0.56, 0.13), (0.62, 0.12), (0.62, 0.0)],
        16,
    )
    bar = lathe(
        "bar",
        "metal",
        Vector((0, BAR_Y, BAR_Z)),
        Vector((1, 0, 0)),
        [(-HALF_WIDTH + 0.04, 0.0), (-HALF_WIDTH + 0.04, 0.045), (HALF_WIDTH - 0.04, 0.045), (HALF_WIDTH - 0.04, 0.0)],
        10,
    )
    stands = [box(f"bar_stand{i}", "metal", (x, BAR_Y, DRUM_Z), (x, BAR_Y, BAR_Z), 0.025, 0.04, up_hint=(0, -1, 0)) for i, x in enumerate((0.58, -0.58))]
    hitch = box("hitch", "axle", (0, BACK, FLOOR + 0.08), (0, BACK + 0.16, FLOOR + 0.08), 0.12, 0.08, power=4)
    parts = [rigid(p, "cart") for p in (*back, *front, floor, hitch, drum, bar, *axles, *stands)]
    parts += [rigid(p, "cart") for p in sides] + [mirror(rigid(p, "cart"), p.name + ".R") for p in sides]
    parts += wheel("wheel_rl", Vector((WHEEL_X, AXLE_Y, AXLE_Z)), "wheel_rear") + wheel("wheel_rr", Vector((-WHEEL_X, AXLE_Y, AXLE_Z)), "wheel_rear")
    parts += wheel("wheel_fl", Vector((WHEEL_X, -AXLE_Y, AXLE_Z)), "wheel_front.L") + wheel("wheel_fr", Vector((-WHEEL_X, -AXLE_Y, AXLE_Z)), "wheel_front.R")
    return parts + lantern_parts()


def lantern_parts() -> list[Part]:
    """A copper lantern on a hook: a ring handle, a pointed cap, a glowing glass body framed in copper and a base."""
    top = LANTERN_TOP
    hook = loft(
        "lantern_hook",
        "metal",
        [HOOK + Vector((0, 0, 0.04)), HOOK + Vector((0, -0.08, 0.08)), top + Vector((0, 0, 0.02))],
        ellipse(lambda t: 0.018, lambda t: 0.018),
        6,
        6,
        (1, 0, 0),
    )
    handle = loft(
        "lantern_bail",
        "copper",
        [top + Vector((x, 0, z)) for x, z in ((-0.069, -0.095), (-0.06, -0.035), (0, 0.006), (0.06, -0.035), (0.069, -0.095))],
        ellipse(lambda t: 0.014, lambda t: 0.014),
        6,
        10,
        (0, -1, 0),
    )
    cap = lathe(
        "lantern_cap",
        "copper",
        top,
        Vector((0, 0, -1)),
        [(0.074, 0.0), (0.074, 0.06), (0.105, 0.074), (0.154, 0.201), (0.177, 0.201), (0.183, 0.15), (0.183, 0.0)],
        4,
        math.pi / 4,
    )
    glass = box("lantern_glass", "glass", top + Vector((0, 0, -0.15)), top + Vector((0, 0, -0.46)), 0.11, 0.11, power=10, along=2, up_hint=(0, -1, 0))
    base = box("lantern_base", "copper", top + Vector((0, 0, -0.46)), top + Vector((0, 0, -0.53)), 0.14, 0.14, power=10, up_hint=(0, -1, 0))
    cage = [
        box(f"cage_{x}_{y}", "copper", top + Vector((x, y, -0.171)), top + Vector((x, y, -0.465)), 0.013, 0.013, around=8, up_hint=(0, -1, 0))
        for x in (-0.104, 0.104)
        for y in (-0.104, 0.104)
    ]
    return [rigid(hook, "cart")] + [rigid(p, "lantern") for p in (handle, cap, glass, base, *cage)]


def parts(_spec: dict[str, BoneSpec]) -> list[Part]:
    return head_parts() + hair_parts() + body_parts() + cart_parts()
