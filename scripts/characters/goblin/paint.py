"""Goblin's palette and painters, from his Chocobo Racing in-game look; hues measured from the PS1 race view.

Tan skin, a red-orange helmet, white eyes with black pupils, a magenta-violet mane, a green chest band, a white
bandage, a grey bracelet and a dark brown club. The Gob-Cart H4 has light planks with dark seams, grey riveted iron
posts, wooden disc wheels with iron axle caps, a darker drum and axles, and a copper lantern with a warm glow.

Each painter gets u (around the part) and v (along it) in [0, 1] and returns RGB. For lofts the ring angle is
a = 2 pi u - pi / 2: sin(a) points along the loft's up hint and cos(a) to its side. Lathes start their ring at the side.
"""

from __future__ import annotations

import math

import numpy as np

from pipeline.atlas import Painter, band, fill, hex_rgb, mix

from .model import BAND_Z, BODY_BOTTOM, BODY_TOP, HELMET_BOX, WHEEL_PROFILE, WHEEL_RADIUS

SKIN, SKIN_LIGHT, SKIN_DARK = "#d9a074", "#f0c49c", "#a86c48"
EAR_INNER = "#b96c57"
HELMET, HELMET_LIGHT, HELMET_DARK, HELMET_STRIPE = "#d4502a", "#f4844a", "#8c2a0c", "#f6b07a"
HAIR, HAIR_LIGHT, HAIR_DARK = "#cc68d0", "#f0b0ee", "#84368e"
BAND, BAND_DARK = "#3e9a34", "#26641e"
EYE, PUPIL = "#f8f8f4", "#141014"
MOUTH = "#5a1a14"
BANDAGE, BANDAGE_LINE = "#f4f2ee", "#a79b88"
METAL, METAL_LIGHT, METAL_DARK = "#a2a8b2", "#dfe3e8", "#5e6470"
CLUB, CLUB_KNOT = "#5c2c16", "#82482a"
PLANK, PLANK_LIGHT, SEAM = "#ecca86", "#f8e2aa", "#6c4a24"
POST, RIVET = "#7a7e88", "#c9cdd4"
WHEEL, WHEEL_TREAD, WHEEL_RING = "#dcb46c", "#a8803e", "#b88e50"
AXLE, DRUM = "#6e4a2a", "#a87842"
COPPER, COPPER_DARK, GLASS = "#c0703a", "#6e3818", "#ffe7a0"
OUTLINE = "#2a1a12"
"""Ink colour of the outline hull: a dark brown that suits the wood and the tan skin."""
AO_STRENGTH = 0.3


def angle(u: np.ndarray) -> np.ndarray:
    return -np.pi / 2 + 2 * np.pi * u


def shaded(base: str, light: str, dark: str, k: float = 0.6) -> Painter:
    """One colour, lighter on top (toward the up hint) and darker underneath."""

    def painter(u: np.ndarray, v: np.ndarray) -> np.ndarray:
        up = np.sin(angle(u))
        img = mix(fill(base, u), fill(light, u), np.clip(up - 0.3, 0, 1) * k)
        return mix(img, fill(dark, u), np.clip(-up, 0, 1) * k)

    return painter


def flat(colour: str) -> Painter:
    return lambda u, v: fill(colour, u)


def skin(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return fill(SKIN, u)


def nose(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    a = angle(u)
    radius = np.sqrt(np.clip(1 - (2 * v - 1) ** 2, 0, 1))
    x, y = radius * np.cos(a), radius * np.sin(a)
    nostril = np.hypot((np.abs(x) - 0.42) / 0.133, (y + 0.21 + 0.25 * (np.abs(x) - 0.42)) / 0.072)
    img = shaded(SKIN, SKIN_LIGHT, SKIN_DARK, 0.3)(u, v)
    return mix(img, fill("#94573c", u), np.clip((1 - nostril) * 3, 0, 1) * (v > 0.5))


def helmet(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Red-orange, a touch darker toward the lower edge, with a pale stripe over the crown from front to back and the
    small vent hole near the top."""
    a = angle(u)
    height = 0.995 * (1 - (1 - np.minimum(v / 0.93, 1)) ** 1.4)
    radius = (1 - height**HELMET_BOX) ** (1 / HELMET_BOX) * np.minimum(1, (1 - v) / 0.07)
    x, y = np.abs(np.cos(a)), np.abs(np.sin(a))
    across = radius * x / (x**3.4 + y**3.4) ** (1 / 3.4)
    panel = np.clip((x - 0.8) * 9, 0, 1) * np.clip((0.84 - v) * 7, 0, 1)
    img = mix(fill(HELMET, u), fill(HELMET_DARK, u), 0.13 * panel + 0.33 * np.exp(-11 * v))
    img = mix(img, fill(HELMET_LIGHT, u), 0.23 * np.clip(v * 2 - 0.4, 0, 1))
    img = mix(img, fill(HELMET_DARK, u), band(across, 0.105, 0.025, 0.012) * 0.52)
    img = mix(img, fill(HELMET_STRIPE, u), np.clip((0.082 - across) * 80, 0, 1) * 0.87)
    hole = np.hypot((v - 0.76) / 0.048, (a - 2.0) / 0.075)
    return mix(img, fill(HELMET_DARK, u), np.clip((1 - hole) * 3, 0, 1))


def rim(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """The rolled rim: lighter along its top, which catches the light."""
    return shaded(HELMET, HELMET_LIGHT, HELMET_DARK, 0.5)(u, v)


def ear(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Tan, with a darker inner hollow on the front face."""
    a = angle(u)
    hollow = np.sin(a) - (0.56 + (v - 0.43) ** 2)
    img = mix(fill(SKIN, u), fill(EAR_INNER, u), np.clip(hollow * 13, 0, 1))
    fold = np.clip(1 - np.abs(hollow + 0.073) * 11, 0, 1) * (np.cos(a) > 0)
    return mix(img, fill(SKIN_LIGHT, u), fold * 0.65)


def eye(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    x, y = 2 * u - 1, 2 * v - 1
    iris = np.hypot((x + 0.08) / 0.51, (y - 0.06) / 0.59)
    img = mix(fill(EYE, u), fill("#795840", u), np.clip((1 - iris) * 18, 0, 1))
    img = mix(img, fill(PUPIL, u), np.clip((0.83 - iris) * 17, 0, 1))
    glint = np.hypot((x + 0.21) / 0.114, (y - 0.28) / 0.12)
    return mix(img, fill(EYE, u), np.clip((1 - glint) * 5, 0, 1))


def hair(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    ridge = np.sin(angle(u) + 0.45 * np.sin(4 * v))
    img = mix(fill(HAIR_DARK, u), fill(HAIR, u), np.clip(0.62 + 0.55 * ridge - 0.22 * (1 - v) ** 2, 0, 1))
    return mix(img, fill(HAIR_LIGHT, u), np.clip((ridge - 0.76) * 3, 0, 1) * np.sin(np.pi * v) * 0.54)


def body(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Bare tan torso with the green chest band."""
    z = BODY_BOTTOM + (BODY_TOP - BODY_BOTTOM) * v
    img = mix(fill(SKIN, u), fill(BAND, u), band(z, (BAND_Z[0] + BAND_Z[1]) / 2, BAND_Z[1] - BAND_Z[0], 0.008))
    return mix(img, fill(BAND_DARK, u), band(z, BAND_Z[0] + 0.02, 0.03, 0.006) + band(z, BAND_Z[1] - 0.02, 0.03, 0.006))


def bandage(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """White wraps with grey lines between the turns."""
    lines = np.clip(np.cos(v * 2 * np.pi * 3 + u * 2 * np.pi) * 3 - 1.6, 0, 1)
    return mix(fill(BANDAGE, u), fill(BANDAGE_LINE, u), lines)


def club(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Dark brown wood with lighter knots on the head."""
    a = angle(u)
    grain = 0.5 + 0.5 * np.sin(4 * a + np.sin(2 * a + 5 * v) + 0.8 * v)
    img = mix(fill(CLUB, u), fill(CLUB_KNOT, u), grain * 0.82)
    return mix(img, fill("#b77848", u), grain**7 * np.clip((v - 0.32) * 2, 0, 1) * 0.57)


def planks(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    row = np.minimum(2, np.floor(v * 3))
    h = v * 3 - row
    x = u - np.choose(row.astype(int), [0.28, 0.74, 0.45])
    y = h - 0.61 + 0.17 * row + 0.075 * np.sin(9 * u + row)
    swell = np.exp(-38 * x**2 - 6 * y**2)
    fibre = np.sin(15 * h + 1.4 * np.sin(5 * u + row) + 3.7 * swell)
    img = mix(fill(PLANK, u), fill("#ba874c", u), 0.1 * row + 0.12 * fibre**4 + 0.13 * (1 - h))
    knot = np.hypot(x * (12 + 4 * row), y * 10)
    img = mix(img, fill(SEAM, u), (0.35 * np.exp(-3.3 * knot**2) + 0.25 * band(knot, 1.05, 0.16, 0.11) * np.clip(0.4 + 6 * x, 0, 1)) * (row != 1))
    img = mix(img, fill(SEAM, u), 0.63 * np.clip((0.06 - h) * 22, 0, 1))
    return mix(img, fill(PLANK_LIGHT, u), np.clip((h - 0.89) * 9, 0, 1) * 0.65)


def post(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    a = angle(u)
    edge = np.abs(np.sin(2 * a)) ** 5
    img = mix(fill("#5a6370", u), fill(POST, u), 0.48 + 0.18 * np.cos(2 * a))
    return mix(img, fill(METAL_LIGHT, u), edge * 0.27)


def wheel_regions() -> list[float]:
    """The v of each wheel profile point, by arc length along the profile."""
    lengths = [0.0]
    for (x0, r0), (x1, r1) in zip(WHEEL_PROFILE, WHEEL_PROFILE[1:], strict=False):
        lengths.append(lengths[-1] + math.hypot(x1 - x0, r1 - r0))
    return [length / lengths[-1] for length in lengths]


def wheel(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Iron axle caps, a lighter hub boss, end-grain rings on the faces and a darker worn tread."""
    k = wheel_regions()
    side = np.minimum(v, 1 - v)
    radius = np.interp(side, k[:8], [r / WHEEL_RADIUS for _, r in WHEEL_PROFILE[:8]])
    x, y = radius * np.cos(2 * np.pi * u), radius * np.sin(2 * np.pi * u)
    grain = np.sin(y * 18 + 1.8 * np.sin(x * 2.9) + 0.9 * np.sin(y * 8 + x))
    join = band(np.abs(y), 0.38, 0.033, 0.015)
    img = mix(fill(WHEEL, u), fill(WHEEL_RING, u), 0.2 * (y < -0.38) + 0.34 * grain**4)
    img = mix(img, fill(AXLE, u), join * 0.68)
    img = mix(img, fill(WHEEL_TREAD, u), np.clip((side - k[6]) * 55, 0, 1))
    iron = mix(fill(METAL_DARK, u), fill(METAL_LIGHT, u), 0.8 * (side < k[1]) + 0.29 * band(side, k[3], 0.041, 0.015))
    return mix(img, iron, np.clip((k[4] - side) * 130, 0, 1))


def glass(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Warm glowing glass behind a copper frame at the four corners, top and bottom."""
    a = angle(u)
    pane = np.abs(np.cos(2 * a)) ** 0.6
    img = mix(fill("#d99447", u), fill(GLASS, u), np.clip(0.3 + 0.75 * pane - 1.3 * (v - 0.48) ** 2, 0, 1))
    return mix(img, fill(COPPER_DARK, u), band(v, 0.94, 0.05, 0.015) * 0.65)


PAINTERS: dict[str, Painter] = {
    "skin": skin,
    "nose": nose,
    "rivet": shaded(RIVET, METAL_LIGHT, METAL_DARK),
    "helmet": helmet,
    "rim": rim,
    "ear": ear,
    "eye": eye,
    "mouth": flat(MOUTH),
    "hair": hair,
    "body": body,
    "bandage": bandage,
    "metal": shaded(METAL, METAL_LIGHT, METAL_DARK),
    "club": club,
    "planks": planks,
    "post": post,
    "wheel": wheel,
    "axle": flat(AXLE),
    "drum": shaded(DRUM, PLANK_LIGHT, AXLE, 0.5),
    "copper": shaded(COPPER, "#e8a070", COPPER_DARK, 0.5),
    "glass": glass,
}

SIZES: dict[str, tuple[int, int]] = {
    "planks": (512, 256),
    "skin": (128, 128),
    "nose": (128, 128),
    "rivet": (32, 32),
    "helmet": (256, 256),
    "hair": (256, 128),
    "wheel": (256, 128),
    "body": (128, 256),
    "eye": (128, 128),
    "ear": (128, 128),
    "rim": (128, 64),
    "post": (64, 256),
    "club": (128, 64),
    "bandage": (64, 64),
    "metal": (64, 64),
    "glass": (64, 64),
    "copper": (64, 64),
    "drum": (64, 64),
    "mouth": (32, 32),
    "axle": (32, 32),
}

BACKGROUND = tuple(float(c) for c in hex_rgb(SKIN))
