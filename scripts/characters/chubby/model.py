"""Chubby Chocobo on the Phat-Burner Plus, after the PS1 Chocobo Racing (1999) model and the official model sheet.

A huge cream-white pear of a chocobo with a pointed nub on the crown, closed happy eyes, a small round orange bill and a
pink thistle on his chest. His short plump wings hug his sides with their tips on the handlebars, and his orange feet sit on the
pedals. The trike is red: one black front wheel in a fork with a brass horn and very wide handlebars, two big black
rear wheels, and a grey twin-cylinder engine with silver exhausts behind his seat.

One armature carries bird and trike. The fork and the wheels have their own bones, which the game turns in code; the
clips never key them. Armature space: +X left, -Y forward, +Z up, in game metres.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

from mathutils import Vector

from bird.model import JAW, Bird, Feather, beak_root, body_weights, eye_frame, normal, point
from bird.model import body as bird_body
from bird.model import skeleton as bird_skeleton
from chubby.coachwork import cylinder_parts, horn_parts, seat, wheel
from pipeline.geometry import Part, box, claw, ellipse, ellipsoid, lathe, loft, mirror, superellipse
from pipeline.scene import BoneSpec
from pipeline.weights import along, rigid

H = math.pi / 2
BIRD = Bird(
    base=0.5,
    height=2.5,
    width=(
        (0, 0.05),
        (0.045, 0.64),
        (0.13, 0.94),
        (0.255, 1.03),
        (0.38, 1.04),
        (0.5, 1.0),
        (0.59, 0.92),
        (0.67, 0.79),
        (0.74, 0.76),
        (0.81, 0.75),
        (0.88, 0.68),
        (0.94, 0.53),
        (0.98, 0.3),
        (1, 0.05),
    ),
    front=(
        (0, 0.05),
        (0.045, 0.66),
        (0.13, 1.02),
        (0.255, 1.12),
        (0.38, 1.12),
        (0.5, 1.08),
        (0.59, 0.92),
        (0.67, 0.76),
        (0.74, 0.72),
        (0.81, 0.71),
        (0.88, 0.65),
        (0.94, 0.5),
        (0.98, 0.29),
        (1, 0.05),
    ),
    back=(
        (0, 0.05),
        (0.045, 0.7),
        (0.13, 1.08),
        (0.255, 1.24),
        (0.38, 1.22),
        (0.5, 1.1),
        (0.59, 0.94),
        (0.67, 0.78),
        (0.74, 0.75),
        (0.81, 0.74),
        (0.88, 0.67),
        (0.94, 0.52),
        (0.98, 0.3),
        (1, 0.05),
    ),
    neck=0.62,
    eye=(0.8, 1.06),
    eye_radii=(0.06, 0.17, 0.05),
    beak=0.745,
    beak_size=(0.5, 0.3, 0.12),
    shoulder=0.5,
    hip=(0.55, 0.12),
    ankle=(0.8, -1.32, 0.74),
    crest=(),
    tufts=(),
    tail=(
        Feather(0.47, -H - 0.2, (-0.51, 0.85, 0.78), 0.49, 0.185),
        Feather(0.47, -H, (0, 1, 0.6), 0.66, 0.215),
        Feather(0.47, -H + 0.2, (0.51, 0.85, 0.78), 0.49, 0.185),
    ),
    wing=(),
    scarf=None,
)

SHOULDER, WRIST, HAND = Vector((0.78, -0.12, 1.96)), Vector((1.4, -0.55, 1.9)), Vector((1.32, -1.1, 1.7))
"""The left wing bulges out past his side from the shoulder and curves in to rest its tip on the handlebar. From behind
the wings show as paddles sticking out past the body at mid height, as in the race view."""
PEDAL = Vector((0.8, -1.5, 0.56))
"""The left pedal, on the end of the front axle."""

FRONT_AXLE, FRONT_RADIUS, FRONT_WIDTH = Vector((0, -1.5, 0.55)), 0.55, 0.42
REAR_AXLE, REAR_RADIUS, REAR_WIDTH = Vector((0, 1.05, 0.6)), 0.6, 0.55
REAR_X = 1.32
"""Rear wheel centres from the middle: wide enough to poke out past the belly from behind, as in the race view."""
STEER_TOP = Vector((0, -1.34, 1.42))
"""Top of the steering axis; the fork bone runs from here down to the front axle."""
GRIP = Vector((1.3, -1.18, 1.6))
"""The left handlebar grip's inner end, under the wing tip."""
CYLINDER_X, CYLINDER_Y = 0.38, 1.3
"""The engine's two upright cylinders, side by side between the rear wheels."""
EXHAUST = (Vector((CYLINDER_X, CYLINDER_Y + 0.02, 1.44)), Vector((CYLINDER_X, CYLINDER_Y + 0.08, 1.56)), Vector((CYLINDER_X, CYLINDER_Y + 0.16, 1.66)))
"""The left exhaust's path from the cylinder head up and back to the tip."""


def m(p: Vector, s: int) -> tuple[float, float, float]:
    return (p.x * s, p.y, p.z)


def skeleton() -> dict[str, BoneSpec]:
    bones = bird_skeleton(BIRD)
    del bones["crest"]
    # His tail sits high on the back, above the engine, so it pivots there.
    root = point(BIRD, BIRD.tail[1].t, -H) - Vector((0, 0.2, 0))
    bones["tail"] = (tuple(root), tuple(root + Vector(BIRD.tail[1].direction).normalized() * 0.5), "hips")
    fa = tuple(FRONT_AXLE)
    bones |= {
        "trike": ((0, 0, 0.45), (0, -0.5, 0.45), "root"),
        "fork": (tuple(STEER_TOP), fa, "trike"),
        "wheel_front": (fa, (fa[0], fa[1] - 0.4, fa[2]), "fork"),
        "wheel_rear": (tuple(REAR_AXLE), tuple(REAR_AXLE + Vector((0, -0.4, 0))), "trike"),
    }
    ankle = Vector(BIRD.ankle)
    for s, side in ((1, "L"), (-1, "R")):
        bones |= {
            f"wing.{side}": (m(SHOULDER, s), m(WRIST, s), "chest"),
            f"wing_tip.{side}": (m(WRIST, s), m(HAND, s), f"wing.{side}"),
            f"foot.{side}": (m(ankle, s), m(ankle + Vector((0, -0.3, -0.1)), s), f"thigh.{side}"),
        }
    return bones


def tube(
    name: str,
    skin: str,
    points: Sequence[Vector | tuple[float, float, float]],
    radius: float,
    around: int = 8,
    along_: int = 6,
    up: tuple[float, float, float] = (0, 0, 1),
) -> Part:
    return loft(name, skin, points, ellipse(lambda t: radius, lambda t: radius), around, along_, up)


def eye_parts() -> list[Part]:
    """Closed, happy eyes: a short dark arc bowed upward on each side of the face."""
    t0, a0 = BIRD.eye
    spread, bow = 0.24, 0.035
    path = []
    for k in range(7):
        x = k / 6 * 2 - 1
        t, a = t0 + bow * (1 - x * x) - 0.012 * x, a0 - spread * x
        path.append(point(BIRD, t, a) + normal(BIRD, t, a) * 0.01)
    _, gaze = eye_frame(BIRD)
    arc = loft("eye", "eye", path, ellipse(lambda t: 0.042 * (0.22 + 0.78 * math.sin(math.pi * t) ** 0.65), lambda t: 0.03), 6, 7, tuple(gaze))
    arc.outline = False
    left = rigid(arc, "eye.L")
    return [left, mirror(left, "eye.R")]


def bill_parts() -> list[Part]:
    """A small, round orange bill pointing forward and a little down from the face, and the lower bill on the jaw
    under it."""
    root = beak_root(BIRD)
    upper = loft(
        "beak",
        "beak",
        [root + Vector(p) for p in ((0, 0.16, 0.06), (0, -0.1, 0.0), (0, -0.25, -0.06), (0, -0.33, -0.13))],
        ellipse(
            lambda t: 0.29 * math.sin(math.pi * (0.25 + 0.75 * t)) ** 0.5 + 0.02,
            lambda t: 0.15 - 0.08 * t,
            lambda t: 0.08 - 0.03 * t,
        ),
        16,
        9,
        (0, 0, 1),
    )
    lower = loft(
        "jaw",
        "jaw",
        [root + Vector(p) for p in (JAW[0], (0, -0.15, -0.1), (0, -0.25, -0.15))],
        ellipse(lambda t: 0.2 - 0.06 * t, lambda t: 0.06, lambda t: 0.07 - 0.03 * t),
        14,
        6,
        (0, 0, 1),
    )
    return [rigid(upper, "head"), rigid(lower, "jaw")]


def nub() -> Part:
    z = BIRD.base + BIRD.height
    crown = loft(
        "nub",
        "feather",
        [(0, 0.07, z - 0.12), (0, 0.11, z + 0.05), (0.018, 0.17, z + 0.17), (0.041, 0.26, z + 0.23)],
        ellipse(lambda t: 0.215 * (1 - t**1.7) + 0.010, lambda t: 0.16 * (1 - t**1.4) + 0.009),
        12,
        7,
        (0, -1, 0),
    )
    return rigid(crown, "head")


def tail_plume(index: int, quill: Feather) -> Part:
    root = point(BIRD, quill.t, quill.angle) - Vector((0, 0.08, 0))
    tip = Vector(quill.direction).normalized() * quill.length
    tip.z += 0.15 if index == 1 else 0.05

    def width(t: float) -> float:
        return quill.width * (0.055 + math.sin(math.pi * (0.18 + 0.82 * t)) ** 0.8)

    plume = loft(
        f"tail{index}",
        "feather",
        [root, root + tip * 0.40 + Vector((0, 0.05, -0.066)), root + tip * 0.78, root + tip],
        ellipse(width, lambda t: width(t) * 0.53),
        10,
        7,
        (0, -0.4, 1),
    )
    return along(plume, [("hips", 0), ("tail", 0.25)], 0.12)


def flower() -> list[Part]:
    """The thistle on his chest: a white tuft with two green leaves, and the pink flower head hanging under it like a
    brush, its florets pointing down."""
    t, a = 0.53, H - 0.08
    n = normal(BIRD, t, a)
    top = point(BIRD, t, a) + n * 0.08
    head_centre = top + n * 0.06 + Vector((0, 0, -0.24))
    weights = body_weights(BIRD, t - 0.05)
    parts = [ellipsoid("thistle", "thistle", tuple(head_centre), (0.19, 0.165, 0.145), axis=(0, -0.12, -1), up_hint=(0, -1, 0), around=12, along=6)]
    parts.append(
        ellipsoid("calyx", "leaf", tuple(head_centre + Vector((0, 0, 0.127))), (0.09, 0.124, 0.128), axis=(0, 0, 1), up_hint=(0, -1, 0), around=10, along=4)
    )
    for k in range(5):
        f = (k - 2) / 2
        base = head_centre + Vector((f * 0.12, 0, -0.08))
        parts.append(claw(f"floret{k}", "thistle", tuple(base), (f * 0.45, -0.2, -1), 0.225 - 0.07 * abs(f), 0.055, curl=(f * 0.2, -0.3, 0), around=5))
    parts.append(ellipsoid("tuft", "tuft", tuple(top + Vector((0, 0, 0.02))), (0.08, 0.11, 0.09), axis=tuple(n), around=10, along=6))
    for s in (-1, 1):
        parts.append(claw(f"leaf{s}", "leaf", tuple(top + Vector((s * 0.08, 0.02, -0.04))), (s, -0.3, -0.4), 0.26, 0.055, curl=(0, -1, 0.3), around=5))
    for p in parts:
        p.weights = [dict(weights) for _ in p.verts]
    return parts


def wing_parts() -> list[Part]:
    """A short, plump wing: a flat paddle from the shoulder that tapers to one rounded tip resting by the grip, with no
    separate feathers that could read as fingers. From behind it shows as a paddle sticking out at mid height."""

    def half_width(t: float) -> float:
        return 0.12 + 0.225 * math.sin(math.pi * t**0.81) ** 0.72 - 0.044 * t

    arm = loft(
        "wing",
        "wing",
        [SHOULDER + Vector((-0.05, 0.28, -0.03)), (1.09, -0.13, 1.94), WRIST - Vector((0.12, 0.01, 0.0)), HAND],
        ellipse(half_width, lambda t: 0.14 + 0.11 * math.sin(math.pi * t) - 0.065 * t),
        14,
        10,
        (0, 0, 1),
    )
    along(arm, [("wing.L", 0), ("wing_tip.L", 0.62)], 0.12)
    return [arm, mirror(arm, "wing.R")]


def leg_parts() -> list[Part]:
    """Thick orange legs from the belly to the pedals, and feet with three white claws."""
    hip_x, hip_t = BIRD.hip
    hip = Vector((hip_x, -0.2, BIRD.base + BIRD.height * hip_t))
    ankle = Vector(BIRD.ankle)
    leg = loft(
        "leg",
        "leg",
        [hip, hip.lerp(ankle, 0.5) + Vector((0.04, 0, 0.04)), ankle],
        ellipse(lambda t: 0.22 - 0.1 * t, lambda t: 0.22 - 0.1 * t),
        12,
        6,
        (0, -1, 0),
    )
    along(leg, [("thigh.L", 0), ("foot.L", 0.92)], 0.06)
    foot = ellipsoid("foot", "leg", tuple(ankle + Vector((0, -0.14, -0.1))), (0.2, 0.15, 0.08), axis=(0, -1, -0.2), around=10, along=5)
    parts = [leg, rigid(foot, "foot.L")]
    for k in range(3):
        x = (k - 1) * 0.11
        base = ankle + Vector((x, -0.26, -0.1))
        parts.append(rigid(claw(f"toe{k}", "claw", tuple(base), (x * 1.5, -1, -0.15), 0.2, 0.065, curl=(0, 0, -1), around=6), "foot.L"))
    return parts + [mirror(p, p.name + ".R") for p in parts]


def trike_parts() -> list[Part]:
    """The Phat-Burner Plus: red frame, fork and handlebars, a brass horn, three black wheels and the twin engine."""
    frame = seat() + [
        rigid(
            tube("frame_main", "frame", [STEER_TOP + Vector((0, 0, -0.25)), (0, -0.85, 0.5), (0, 0.2, 0.36), (0, 0.75, 0.42), REAR_AXLE], 0.08, 8, 7), "trike"
        ),
        rigid(tube("head_tube", "frame", [STEER_TOP + Vector((0, -0.02, 0.06)), STEER_TOP.lerp(FRONT_AXLE, 0.35)], 0.1, 10, 2, (0, -1, 0)), "trike"),
        rigid(tube("rear_axle", "frame", [REAR_AXLE + Vector((-REAR_X, 0, 0)), REAR_AXLE + Vector((REAR_X, 0, 0))], 0.075, 8, 1, (0, -1, 0)), "trike"),
        rigid(tube("bumper", "frame", [(-0.62, 1.42, 0.3), (-0.4, 1.62, 0.28), (0.4, 1.62, 0.28), (0.62, 1.42, 0.3)], 0.07, 8, 10, (0, 0, 1)), "trike"),
    ]
    left_frame = [rigid(tube("stay", "frame", [(0.25, -0.2, 0.38), (0.75, 0.55, 0.5), REAR_AXLE + Vector((0.9, 0, 0))], 0.065, 8, 5), "trike")]
    left_frame.extend(
        [
            rigid(tube("bumper_mount", "frame", [(0.89, 1.05, 0.58), (0.73, 1.27, 0.45), (0.60, 1.44, 0.30)], 0.066, 8, 3), "trike"),
            rigid(tube("saddle_stay", "frame", [(0.39, -0.32, 0.38), (0.72, 0.30, 0.58), (0.68, 0.61, 0.66)], 0.057, 8, 3), "trike"),
        ]
    )
    # The engine: a grey crankcase between the rear wheels with two upright finned cylinders, dark heads and silver
    # exhausts rising behind; from the chase camera they read as two grey stacks between the black wheels.
    case = loft(
        "crankcase",
        "engine",
        [(-0.6, CYLINDER_Y, 0.6), (0.6, CYLINDER_Y, 0.6)],
        superellipse(lambda t: 0.24, lambda t: 0.18, 3.0),
        16,
        4,
        (0, 0, 1),
    )
    engine = [rigid(case, "trike")]
    cover = box("case_cover", "cap", (0, CYLINDER_Y + 0.214, 0.6), (0, CYLINDER_Y + 0.258, 0.6), 0.236, 0.086, 3, 12)
    cover.outline = False
    engine.append(rigid(cover, "trike"))
    for sign in (-1, 1):
        stud = lathe(
            f"cover_stud{sign}", "metal", (sign * 0.16, CYLINDER_Y + 0.258, 0.6), (0, 1, 0), [(0, 0.032), (0.009, 0.032), (0.015, 0.026), (0.015, 0)], 6
        )
        stud.outline = False
        engine.append(rigid(stud, "trike"))
    left_engine = cylinder_parts(CYLINDER_X, CYLINDER_Y, EXHAUST)
    # The fork, the handlebars with their grips, the horn on the stem and the long front axle with the pedals.
    fork = [
        rigid(tube("stem", "frame", [STEER_TOP + Vector((0, 0.01, -0.1)), STEER_TOP + Vector((0, 0.01, 0.1))], 0.075, 8, 2, (0, -1, 0)), "fork"),
        rigid(
            tube(
                "handlebar",
                "frame",
                [Vector((-GRIP.x, GRIP.y, GRIP.z)), (-0.6, -1.34, 1.54), (0, -1.34, 1.52), (0.6, -1.34, 1.54), GRIP],
                0.065,
                8,
                12,
                (0, -1, 0),
            ),
            "fork",
        ),
        rigid(tube("axle", "axle", [FRONT_AXLE - Vector((PEDAL.x + 0.1, 0, 0)), FRONT_AXLE + Vector((PEDAL.x + 0.1, 0, 0))], 0.04, 6, 1, (0, -1, 0)), "fork"),
    ]
    horn_root = STEER_TOP + Vector((0.49, -0.025, 0.135))
    fork.extend(horn_parts(horn_root))
    left_fork = [
        rigid(box("pedal_tread", "pedal", (PEDAL.x, PEDAL.y + 0.12, PEDAL.z), (PEDAL.x, PEDAL.y - 0.13, PEDAL.z), 0.132, 0.045, 4, 8), "fork"),
        rigid(
            tube(
                "fork_leg",
                "frame",
                [
                    FRONT_AXLE + Vector((0.27, 0, 0)),
                    STEER_TOP.lerp(FRONT_AXLE, 0.45) + Vector((0.2, 0, 0)),
                    STEER_TOP.lerp(FRONT_AXLE, 0.2) + Vector((0.05, 0, 0)),
                ],
                0.065,
                8,
                6,
            ),
            "fork",
        ),
        rigid(tube("grip", "grip", [GRIP, GRIP + Vector((0.3, 0.06, 0.05))], 0.08, 10, 1, (0, -1, 0)), "fork"),
        rigid(ellipsoid("pedal", "horn", tuple(FRONT_AXLE + Vector((PEDAL.x + 0.1, 0, 0))), (0.06, 0.08, 0.08), axis=(1, 0, 0), around=8, along=4), "fork"),
    ]
    wheels = wheel("wheel_front", FRONT_AXLE, FRONT_RADIUS, FRONT_WIDTH, "wheel_front")
    left_wheels = wheel("wheel_rear", REAR_AXLE + Vector((REAR_X, 0, 0)), REAR_RADIUS, REAR_WIDTH, "wheel_rear")
    left = left_frame + left_engine + left_fork + left_wheels
    return frame + engine + fork + wheels + left + [mirror(p, p.name + ".R") for p in left]


def parts(_spec: dict[str, BoneSpec]) -> list[Part]:
    return [
        bird_body(BIRD, 36, 30),
        nub(),
        *eye_parts(),
        *bill_parts(),
        *flower(),
        *wing_parts(),
        *(tail_plume(i, quill) for i, quill in enumerate(BIRD.tail)),
        *leg_parts(),
        *trike_parts(),
    ]
