"""Black Magician on the MagiCloud MK-1, after his PS1 Chocobo Racing (1999) in-game model.

A small mage standing on a cloud: a tall orange cone hat with a wide, drooping brim and a tip that bends back, two
glowing yellow eyes in a black face, a high purple collar that hides the lower face and runs into a capelet and a wide
cape down his back, a round tunic in cyan and pale yellow vertical stripes gathered at the hips, orange gloves and
legs, and a brown wooden staff with a curled head in his right hand. The MagiCloud MK-1 is a flat, lumpy white cloud
of round puffs that he stands on with his feet apart, with a wisp rising between his legs.

One armature carries the mage and the cloud. The hat's tip sways on a spring in code, so no clip keys it. The rest pose
is the riding pose. Units are game metres; armature space has +X left, -Y forward, +Z up.
"""

from __future__ import annotations

import math

from mathutils import Matrix, Vector

from pipeline.geometry import Part, Vec, claw, ellipse, ellipsoid, lathe, line, loft, mirror, patch, polyline, smoothstep, spline, thicken
from pipeline.scene import BoneSpec
from pipeline.weights import along, rigid

CLOUD = Vector((0, 0.05, 0.58))
"""Centre of the cloud's flat body; it hovers with its bottom at about 0.3."""
PUFFS = (
    ((0.66, 0.14, 0.77), 0.43, "puff.L"),
    ((0.46, -0.47, 0.615), 0.39, "puff.L"),
    ((0.32, 0.52, 0.65), 0.37, "puff.L"),
)
"""(centre, radius, bone) of the round puffs on the cloud's left half; the right half mirrors them. From behind, the
biggest puffs swell up at the sides to about the cape's hem, with his legs showing between them, as in the original."""
MIDDLE_PUFFS = (((0, -0.66, 0.62), 0.34),)
"""A puff on the middle line in front, kept low so his feet and legs show above it."""

J = {
    "hips": (0, 0.02, 1.44),
    "chest": (0, 0.02, 1.84),
    "neck": (0, 0.02, 2.24),
    "head": (0, -0.05, 2.45),
    "hat": (0, 0.02, 2.78),
    "hat_tip": (0, 0.12, 3.31),
    "hip": (0.22, 0.02, 1.46),
    "ankle": (0.3, -0.08, 0.96),
    "shoulder": (0.5, 0.02, 2.0),
    "elbow": (0.78, -0.1, 1.76),
    "wrist": (0.9, -0.3, 1.64),
}
HAND_R = Vector((-0.96, -0.38, 1.62))
"""The right fist, which grips the staff."""
STAFF_FOOT, STAFF_TOP = Vector((-0.9, -0.44, 0.92)), Vector((-1.06, -0.3, 2.92))
CURL_RADIUS, CURL_TURNS = 0.285, 1.32
"""The staff's head curls outward from its top in a fat spiral that faces the front, about as big as his head."""
BARREL_BOTTOM, BARREL_TOP = 1.3, 2.14
BARREL_WIDTH = ((0, 0.26), (0.12, 0.5), (0.35, 0.66), (0.65, 0.68), (0.88, 0.6), (1, 0.42))
"""Half width of the striped tunic along its height: gathered at the hips, round at the belly."""
BARREL_DEPTH = 0.86
HEAD_RADII = (0.42, 0.38, 0.36)
"""Half width, half depth and half height of the black head."""
EYE = Vector((0.17, -0.36, 2.5))
BRIM_RADIUS, CONE_BASE = 1.28, 0.62
HAT_PROFILE = (
    (2.74, 0.0),
    (2.72, CONE_BASE),
    (2.66, 0.95),
    (2.58, 1.2),
    (2.55, 1.25),
    (2.57, BRIM_RADIUS),
    (2.61, 1.24),
    (2.68, 1.1),
    (2.75, 0.86),
    (2.81, 0.7),
    (2.9, CONE_BASE),
    (3.08, 0.55),
    (3.3, 0.43),
    (3.53, 0.29),
    (3.7, 0.15),
    (3.79, 0.06),
    (3.81, 0.0),
)
"""The hat's outline from the middle of the brim's underside out to the rim, back over the brim's top and up the cone
to the tip, as (height, radius), before the brim is shaped by `brim`. The broad cone stands about as tall as the brim is
wide, as on the select screen."""
BRIM_DROOP = (-0.23, 0.38)
"""How far the brim's rim hangs down in front (negative turns it up) and at the back. From the PS1 chase camera the brim is a wide, floppy
straw mound that droops all round, nearly to the top of the cape, and hides most of the cone."""
BRIM_FRONT = 0.36
"""How much shorter the brim is in front, so the eyes still show under it from the menu camera."""
HAT_TILT = -0.12
"""The hat sits tipped back a little, so the eyes show under the front of the brim."""
TIP_BEND = (0.3, -0.1)
"""How far the top of the cone bends back (+Y) and to his right (-X), at the very tip."""


def m(p: Vec, s: int) -> tuple[float, float, float]:
    return (p[0] * s, p[1], p[2])


def skeleton() -> dict[str, BoneSpec]:
    bones: dict[str, BoneSpec] = {
        "root": ((0, 0, 0), (0, -0.4, 0), None),
        "cloud": (tuple(CLOUD), tuple(CLOUD + Vector((0, -0.5, 0))), "root"),
        "puff": ((0, -0.74, 0.6), (0, -0.74, 0.9), "cloud"),
        "hips": (J["hips"], J["chest"], "cloud"),
        "chest": (J["chest"], J["neck"], "hips"),
        # The head bone stands upright and pivots in the middle of the face, so turns are yaw and portraits centre on it.
        "head": (J["head"], (0, J["head"][1], J["head"][2] + 0.4), "chest"),
        "eyes": ((0, EYE.y, EYE.z), (0, EYE.y - 0.15, EYE.z), "head"),
        "hat": (J["hat"], J["hat_tip"], "head"),
        "hat_tip": (J["hat_tip"], (0, 0.3, 3.76), "hat"),
        "staff": (tuple(HAND_R), tuple(HAND_R + (STAFF_TOP - STAFF_FOOT).normalized() * 0.5), "forearm.R"),
    }
    for s, side in ((1, "L"), (-1, "R")):
        bones |= {
            f"puff.{side}": (m((0.7, 0.1, 0.75), s), m((0.7, 0.1, 1.05), s), "cloud"),
            f"leg.{side}": (m(J["hip"], s), m(J["ankle"], s), "hips"),
            f"arm.{side}": (m(J["shoulder"], s), m(J["elbow"], s), "chest"),
            f"forearm.{side}": (m(J["elbow"], s), m(J["wrist"], s), f"arm.{side}"),
            f"cape.{side}": (m((0.42, 0.62, 2.12), s), m((0.56, 0.82, 1.5), s), "chest"),
        }
    return bones


# The MagiCloud MK-1.


def cloud_parts() -> list[Part]:
    """A flat cloud body ringed and topped with round puffs, and a wisp rising between his feet."""
    body = ellipsoid("cloud", "cloud", CLOUD, (0.26, 0.95, 0.85), axis=(0, 0, 1), around=18, along=8, up_hint=(0, -1, 0))
    out = [rigid(body, "cloud")]
    left = []
    for i, (centre, r, bone) in enumerate(PUFFS):
        puff = ellipsoid(f"puff{i}", "cloud", centre, (r * (0.76 - i * 0.04), r * 1.05, r * 1.24), axis=(0, 0, 1), around=16, along=8, up_hint=(0, -1, 0))
        for p, (u, t) in zip(puff.verts, puff.params, strict=True):
            a = u * math.tau
            lobe = 1 + (0.08 * math.cos(3 * a + i) + 0.05 * math.sin(2 * a - i)) * math.sin(math.pi * t)
            p.x = centre[0] + (p.x - centre[0]) * lobe + (0.06 - 0.10 * i) * t**2
            p.y = centre[1] + (p.y - centre[1]) * lobe + 0.09 * (t - 0.5) * (1 - i)
        left.append(rigid(puff, bone))
    for i, (centre, r) in enumerate(MIDDLE_PUFFS):
        out.append(
            rigid(ellipsoid(f"puff_mid{i}", "cloud", centre, (r * 0.63, r * 1.35, r * 1.10), axis=(0, 0, 1), around=16, along=8, up_hint=(0, -1, 0)), "puff")
        )
    wisp = ellipsoid("wisp", "cloud", (0, -0.04, 1.04), (0.32, 0.12, 0.11), axis=(0, 0, 1), around=12, along=8, up_hint=(0, -1, 0))
    for p, (_, t) in zip(wisp.verts, wisp.params, strict=True):
        p.x = p.x * (1.45 - t) + 0.10 * t**2
        p.y += 0.12 * t**2
    out.append(rigid(wisp, "cloud"))
    right = [mirror(p, p.name + ".R") for p in left]
    for part in right:
        for p, (_, t) in zip(part.verts, part.params, strict=True):
            p.y += 0.13 * t * smoothstep(-0.25, 0.60, p.y)
            p.z += 0.045 * t * smoothstep(0.25, 0.65, p.y)
    puffs = out[1:] + left + right
    # Only the cloud's body carries the ink outline: an outline round every puff reads as a pile of snowballs, while
    # the original's puffs melt into one soft lump.
    for p in puffs:
        p.outline = False
    return [out[0], *puffs]


# The Black Magician.


def head_parts() -> list[Part]:
    """The black head, the glowing eyes and the hat with its drooping brim and bent tip."""
    rx, ry, rz = HEAD_RADII
    head = ellipsoid("head", "face", J["head"], (rz, rx, ry), axis=(0, 0, 1), around=20, along=12, up_hint=(0, -1, 0))
    eye = ellipsoid("eye", "eye", EYE + Vector((0.008, -0.047, 0)), (0.034, 0.105, 0.108), axis=(0.38, -1, 0.10), around=20, along=6)
    eye.outline = False
    hat = lathe("hat", "hat", (0, J["hat"][1], 0), (0, 0, 1), HAT_PROFILE, 96)
    base, tip, pivot = 2.96, HAT_PROFILE[-1][0], Vector(J["hat"])
    tilt = Matrix.Rotation(HAT_TILT, 3, "X")
    for v in hat.verts:
        brim(v, J["hat"][1])
        k = smoothstep(base, tip, v.z) ** 1.4
        crown = smoothstep(2.80, 3.14, v.z)
        a = math.atan2(v.y - pivot.y, v.x)
        dent = 1 + crown * (0.048 * math.cos(3 * a + 3 * k) - 0.038 * math.sin(2 * a - 5 * k))
        v.y = pivot.y + (v.y - pivot.y) * dent + TIP_BEND[0] * k
        v.x = v.x * dent + TIP_BEND[1] * k - 0.08 * k**2
        v[:] = pivot + tilt @ (v - pivot)
    # The brim and the lower cone follow the hat bone; the upper cone blends into the tip so the spring bends it.
    along(hat, [("hat", 0), ("hat_tip", 0.8)], 0.08)
    rigid(eye, "eyes")
    return [rigid(head, "head"), eye, mirror(eye, "eye.R"), hat]


def brim(v: Vector, centre_y: float) -> None:
    """Shapes the brim beyond the cone's base: shorter in front, drooping at the sides and most at the back, with a
    ragged rim. The front turns up a little, so the eyes show under it."""
    dx, dy = v.x, v.y - centre_y
    r = math.hypot(dx, dy)
    if r <= CONE_BASE:
        return
    k = min(1.0, (r - CONE_BASE) / (BRIM_RADIUS - CONE_BASE)) ** 1.6
    back = ((dy / r + 1) / 2) ** 0.7
    a = math.atan2(dy, dx)
    wave = math.sin(4 * a - 0.6) + 0.48 * math.sin(7 * a + 0.9)
    bundle = (0.5 + 0.5 * math.cos(15 * a + 1.9 * math.sin(3 * a))) ** 1.6
    splinter = (0.5 + 0.5 * math.cos(32 * a - 1.5 * math.cos(7 * a))) ** 2
    split_tip = (0.5 + 0.5 * math.cos(11 * a - 0.8 * math.sin(5 * a))) ** 12
    fringe = (0.081 * bundle + 0.036 * splinter + 0.094 * split_tip * back - 0.04) * k**3
    reach = (CONE_BASE + (r - CONE_BASE) * (1 - BRIM_FRONT * (1 - back) ** 2) + 0.036 * wave * k + fringe) / r
    v.x, v.y = dx * reach, centre_y + dy * reach
    v.z -= k * (BRIM_DROOP[0] + (BRIM_DROOP[1] - BRIM_DROOP[0]) * back + (0.045 + 0.028 * back) * wave) + (0.65 + 0.6 * back) * fringe


def collar_parts() -> list[Part]:
    """The high collar that hides the lower face, the capelet over the shoulders and the cape down the back."""
    ring = []
    for k in range(13):
        a = -math.pi / 2 + math.tau * k / 12
        front = max(0.0, math.sin(a))
        ring.append((0.44 * math.cos(a), 0.0 - 0.42 * math.sin(a), 2.2 + 0.03 * front + 0.12 * max(0.0, -math.sin(a))))
    collar = loft("collar", "robe", ring, ellipse(lambda t: 0.15, lambda t: 0.13), 10, 30, (0, 0, 1))
    capelet = loft(
        "capelet",
        "robe",
        [(0, 0.02, 2.3), (0, 0.02, 2.0)],
        ellipse(lambda t: spline(((0, 0.44), (0.55, 0.69), (1, 0.76)), t), lambda t: spline(((0, 0.42), (0.55, 0.60), (1, 0.67)), t)),
        32,
        8,
        (0, -1, 0),
    )
    for p, (u, v) in zip(capelet.verts, capelet.params, strict=True):
        p.z += v**2 * (0.025 * math.cos(math.tau * 6 * u) - 0.045 * max(0, -p.y))
    top = polyline([(-0.74, 0.18, 2.1), (-0.54, 0.52, 2.18), (0, 0.68, 2.2), (0.54, 0.52, 2.18), (0.74, 0.18, 2.1)])
    hem = polyline([(-0.92, 0.29, 1.52), (-0.68, 0.76, 1.43), (-0.06, 0.94, 1.36), (0.68, 0.78, 1.43), (0.94, 0.26, 1.54)])
    sheet = patch("cape", "cape", (top, line(top(1), hem(1)), hem, line(top(0), hem(0))), 24, 6)
    for p, (u, v) in zip(sheet.verts, sheet.params, strict=True):
        fold = math.cos(cape_phase(u, v))
        p.y += (0.022 + 0.067 * v) * fold + 0.05 * math.sin(math.pi * v)
        p.z += 0.044 * v**2 * fold
    outside, inside = thicken(sheet, 0.05, "cape", "lining", (0, 1, 0))
    for i, (u, v) in enumerate(sheet.params):
        if u in (0, 1) or v in (0, 1):
            outside.verts[i] = inside.verts[i] = sheet.verts[i]
    for part in (outside, inside):
        cape_weights(part)
    return [rigid(collar, "chest"), rigid(capelet, "chest"), outside, inside]


def cape_phase(u: float, v: float) -> float:
    return math.tau * (4.4 * u + 0.54 * (u - 0.5) ** 2 + 0.33 * v * (u - 0.4))


def cape_weights(part: Part) -> None:
    """The cape hangs from the chest at its top (v = 0) and swings on two bones below, one for each half (u = 0 is his
    right side)."""
    out = []
    for u, v in part.params:
        hang = smoothstep(0.05, 0.4, v)
        left = smoothstep(0.25, 0.75, u)
        w = {"chest": 1 - hang, "cape.L": hang * left, "cape.R": hang * (1 - left)}
        out.append({k: x for k, x in w.items() if x > 1e-3})
    part.weights = out


def body_parts() -> list[Part]:
    """The striped tunic, legs with pointed shoes, arms in orange gloves, an open left hand and the right fist."""
    barrel = loft(
        "tunic",
        "tunic",
        [(0, 0.02, BARREL_BOTTOM), (0, 0.02, BARREL_TOP)],
        lambda t, a: (spline(BARREL_WIDTH, t) * math.cos(a), spline(BARREL_WIDTH, t) * BARREL_DEPTH * math.sin(a)),
        34,
        12,
        (0, -1, 0),
    )
    along(barrel, [("hips", 0), ("chest", 0.6)], 0.15)
    hip, ankle = Vector(J["hip"]), Vector(J["ankle"])
    leg = loft("leg", "boot", [hip, hip.lerp(ankle, 0.5), ankle], ellipse(lambda t: 0.12 - 0.02 * t, lambda t: 0.12 - 0.02 * t), 10, 6, (0, -1, 0))
    shoe = loft(
        "shoe",
        "boot",
        [ankle + Vector((0, 0.1, -0.02)), ankle + Vector((0, -0.12, -0.04)), ankle + Vector((0.02, -0.3, 0.0)), ankle + Vector((0.03, -0.38, 0.08))],
        ellipse(lambda t: 0.13 * (1 - 0.6 * t**2), lambda t: 0.1 * (1 - 0.5 * t**2)),
        10,
        8,
        (0, 0, 1),
    )
    shoulder, elbow, wrist = (Vector(J[k]) for k in ("shoulder", "elbow", "wrist"))
    arm = loft("arm", "glove", [shoulder, elbow, wrist], ellipse(lambda t: 0.14 - 0.035 * t, lambda t: 0.14 - 0.035 * t), 10, 10, (0, 0, 1))
    along(arm, [("arm.L", 0), ("forearm.L", 0.5)], 0.12)
    left = [rigid(leg, "leg.L"), rigid(shoe, "leg.L"), arm]
    return [barrel, *left, *[mirror(p, p.name + ".R") for p in left], *open_hand(), *fist()]


def open_hand() -> list[Part]:
    """His left hand, open with the fingers spread, as he holds it out on the select screen."""
    wrist = Vector(J["wrist"])
    palm = ellipsoid("palm", "glove", wrist + Vector((0.03, -0.08, -0.02)), (0.13, 0.12, 0.08), axis=(0.25, -1, -0.15), around=12, along=8)
    out = [rigid(palm, "forearm.L")]
    for i, (d, length) in enumerate((((0.2, -1, 0.05), 0.2), ((0.45, -0.9, -0.05), 0.2), ((0.75, -0.6, -0.1), 0.17), ((-0.5, -0.8, 0.35), 0.15))):
        base = wrist + Vector((0.03, -0.12, -0.02)) + Vector(d).normalized() * 0.05
        out.append(rigid(claw(f"finger{i}", "glove", base, d, length, 0.045, curl=(0, 0, -1), around=7), "forearm.L"))
    return out


def fist() -> list[Part]:
    """His right fist, closed round the staff."""
    fist = ellipsoid("fist", "glove", HAND_R + Vector((0.03, 0.02, 0)), (0.14, 0.14, 0.13), axis=(0, 0, 1), around=12, along=8, up_hint=(0, -1, 0))
    thumb = claw("thumb", "glove", HAND_R + Vector((0.08, -0.08, 0.06)), (-0.6, -0.5, 0.3), 0.12, 0.045, curl=(0, 0, -1), around=7)
    return [rigid(fist, "forearm.R"), rigid(thumb, "forearm.R")]


def staff_parts() -> list[Part]:
    """A wooden shaft from below his fist up past the hat's brim, ending in a fat spiral curl that faces the front."""
    centre = STAFF_TOP - Vector((CURL_RADIUS, 0, 0))
    pts = [STAFF_FOOT, STAFF_FOOT.lerp(STAFF_TOP, 0.35), STAFF_FOOT.lerp(STAFF_TOP, 0.72) + Vector((0.028, 0.02, 0)), STAFF_TOP - Vector((0, 0, 0.13))]
    for k in range(25):
        s = k / 24
        a = math.tau * CURL_TURNS * s
        r = CURL_RADIUS * (1 - 0.82 * s**1.25)
        pts.append(centre + Vector((r * math.cos(a), -0.045 * s, r * math.sin(a) * 1.13)))
    girth = ((0, 0.05), (0.18, 0.043), (0.45, 0.05), (0.65, 0.078), (0.81, 0.068), (0.95, 0.042), (1, 0.049))
    staff = loft("staff", "wood", pts, ellipse(lambda t: spline(girth, t), lambda t: 0.88 * spline(girth, t)), 10, 50, (0, -1, 0))
    return [rigid(staff, "staff")]


def parts(_spec: dict[str, BoneSpec]) -> list[Part]:
    return cloud_parts() + head_parts() + collar_parts() + body_parts() + staff_parts()
