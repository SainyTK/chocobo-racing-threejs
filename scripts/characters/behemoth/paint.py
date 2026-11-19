"""Behemoth's palette and one painter per skin, from the in-game Chocobo Racing look.

Purple fur with lighter mauve on the backs of the shoulders; yellow stripes across the upper back; red horns, spines,
claws and tail tip; a yellow mane that turns orange at the tips; white eyes with red irises; cream fangs. The tank is
camouflage green on top with mint fenders and grille, tan headlights, dark green tracks with olive pads, and
yellow-green lever knobs.

Each painter gets u (around the part) and v (along it) in [0, 1] and returns RGB. For lofts, u = 0 is the seam and
the ring angle is a = 2 pi u - pi / 2 unless the part moved its seam.
"""

from __future__ import annotations

import numpy as np

from pipeline.atlas import Painter, band, fill, hex_rgb, mix

PURPLE, PURPLE_LIGHT, PURPLE_DARK = "#6c389c", "#8e64c4", "#401c5e"
MAUVE = "#c48ab8"
STRIPE = "#d6b02a"
RED, RED_DARK, RED_LIGHT = "#d8281c", "#8c1210", "#ff6a3a"
MANE, MANE_TIP = "#f6cc2c", "#f0701a"
CAMO, CAMO_DARK, CAMO_LIGHT = "#3f8a44", "#245a2c", "#78b866"
MINT, MINT_DARK = "#a6e6b8", "#5fae7c"
TRACK, PAD = "#1d2a20", "#b6a46c"
OUTLINE = "#1e0f2c"
"""Ink colour of the outline hull, a deep purple-black like the other racers' dark outlines."""


def angle(u: np.ndarray, seam: float = -np.pi / 2) -> np.ndarray:
    return seam + 2 * np.pi * u


def fur(u: np.ndarray, up: np.ndarray) -> np.ndarray:
    """Purple shaded lighter on top and darker underneath, the way the PS1 vertex colours fall."""
    img = mix(fill(PURPLE, u), fill(PURPLE_LIGHT, u), np.clip(up, 0, 1) * 0.45)
    return mix(img, fill(PURPLE_DARK, u), np.clip(-up, 0, 1) * 0.45)


def head(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """The ring's x is the right side and its y is up; v runs from the back of the head to the nose."""
    a = angle(u)
    up, side = np.sin(a), np.cos(a)
    img = fur(u, up)
    # A darker muzzle tip with two nostrils.
    img = mix(img, fill(PURPLE_DARK, u), np.clip((v - 0.86) * 8, 0, 1) * 0.5)
    for s in (-1, 1):
        d = np.hypot((v - 0.93) * 2.6, (side - s * 0.4) * 1.1) + (up < 0) * 9
        img = mix(img, fill("#24082e", u), np.clip((0.07 - d) / 0.02, 0, 1))
    # The mouth line along the bottom of the snout.
    return mix(img, fill("#2a0a30", u), np.clip((-up - 0.7) * 6, 0, 1) * np.clip((v - 0.45) * 4, 0, 1))


def jaw(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    up = np.sin(angle(u))
    img = fur(u, -0.3 - 0.3 * np.abs(up))
    # The inside of the mouth shows as a red band on top when the jaw drops.
    return mix(img, fill("#a3243a", u), np.clip((up - 0.5) * 4, 0, 1))


def torso(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """The ring's y is forward. Yellow stripes run across the upper back, broken at the spine."""
    a = angle(u)
    front, side = np.sin(a), np.cos(a)
    back = np.clip(-front, 0, 1)
    img = fur(u, (v - 0.5) * 0.8)
    reach = np.abs(side)
    sweep = 0.058 * reach - 0.145 * reach**2.8
    stripes = np.zeros_like(v)
    for centre, width, span in ((0.51, 0.069, 0.82), (0.635, 0.083, 0.97), (0.76, 0.076, 0.95), (0.875, 0.062, 0.87)):
        taper = np.clip(1 - (reach / span) ** 3, 0, 1)
        stripe = band(v - sweep, centre, width * taper, 0.008)
        stripes = np.maximum(stripes, stripe * np.clip((span - reach) * 35, 0, 1))
    stripes *= np.clip(back * 6, 0, 1) * np.clip((reach - 0.082) * 30, 0, 1)
    gold = mix(fill(STRIPE, u), fill(MANE, u), 0.25 * back)
    img = mix(img, gold, stripes)
    # A dark red line down the spine, between the red spines.
    img = mix(img, fill(RED_DARK, u), band(side, 0, 0.07, 0.03) * np.clip((back - 0.6) * 4, 0, 1) * np.clip((v - 0.3) * 5, 0, 1) * 0.8)
    # A slightly lighter belly.
    return mix(img, fill(PURPLE_LIGHT, u), np.clip(front - 0.4, 0, 1) * 0.35)


def tail(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    up = np.sin(angle(u, np.pi / 2))
    img = fur(u, up * 1.4)
    blade = mix(fill(RED_DARK, u), fill(RED, u), np.clip(0.65 + 0.4 * up, 0, 1))
    return mix(img, blade, np.clip((v - 0.72 - 0.035 * up) * 13, 0, 1))


def shoulder(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """The ellipsoid runs outward; its ring x is forward. The backs of the shoulders catch a mauve sheen."""
    a = angle(u)
    fwd, up = np.cos(a), np.sin(a)
    img = fur(u, up)
    ridge = 0.46 - 0.5 * v - 0.55 * v**2
    breadth = np.clip(np.sin(np.pi * v), 0, 1) ** 0.75
    patch = band(up, ridge, 1.08 * breadth, 0.22) * np.clip((-fwd - 0.24) * 2.1, 0, 1)
    light = np.clip(0.76 + 0.19 * up - 0.16 * v, 0, 1)
    return mix(img, fill(MAUVE, u), patch * light)


def arm(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return fur(u, np.sin(angle(u)))


def leg(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return fur(u, np.sin(angle(u)) * 0.8)


def claw(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return mix(fill(RED, u), fill(RED_LIGHT, u), np.clip(v * 1.4 - 0.4, 0, 1) * 0.6)


def horn(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    ridge = np.cos(angle(u) - 0.45 * v)
    img = mix(fill(RED_DARK, u), fill(RED, u), np.clip(0.25 + v * 1.65 + 0.28 * ridge, 0, 1))
    return mix(img, fill(RED_LIGHT, u), np.clip(0.35 * v + 0.45 * ridge**8, 0, 1) * (0.25 + v * 0.75))


def ear(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    up = np.sin(angle(u))
    img = fur(u, up)
    return mix(img, fill("#d07ab0", u), np.clip(-up - 0.3, 0, 1) * np.clip(v * 3 - 0.3, 0, 1) * 0.7)


def mane(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    fold = np.cos(angle(u) * 2 - v * 0.75)
    img = mix(fill(MANE, u), fill(MANE_TIP, u), np.clip((v - 0.47) * 2.2 + 0.2 * fold, 0, 1))
    return mix(img, fill("#fff0a0", u), 0.43 * np.clip(-fold, 0, 1) ** 2 * (1 - v))


def fang(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return mix(fill("#f4e6c0", u), fill("#fffbee", u), np.clip(v, 0, 1))


def eye(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """White with a big red iris and a dark pupil at the front, like the select screen's close-up."""
    a = angle(u)
    img = fill("#fbf6f0", u)
    img = mix(img, fill("#e2c8d8", u), np.clip((0.6 - v) * 2, 0, 1) * 0.6)
    radius = 2 * np.sqrt(v * (1 - v))
    x, y = radius * np.cos(a), radius * np.sin(a)
    facing = v > 0.5
    iris = mix(fill("#b0221c", u), fill(RED_LIGHT, u), np.clip(-y + 0.1, 0, 1) * 0.75)
    img = mix(img, fill("#6a0c10", u), np.clip((0.75 - radius) * 48, 0, 1) * facing)
    img = mix(img, iris, np.clip((0.675 - radius) * 40, 0, 1) * facing)
    img = mix(img, fill("#14060a", u), np.clip((0.49 - radius) * 42, 0, 1) * facing)
    glint = np.hypot(x - 0.26, y - 0.32)
    return mix(img, fill("#ffffff", u), np.clip((0.18 - glint) * 28, 0, 1) * facing)


def blotches(u: np.ndarray, v: np.ndarray, scale: float, seed: int) -> np.ndarray:
    """Soft camouflage blotches from a few summed waves, deterministic per seed."""
    rng = np.random.default_rng(seed)
    total = np.zeros_like(u)
    for _ in range(5):
        fu, fv, pu, pv = rng.uniform(1.5, 3.5) * scale, rng.uniform(1.5, 3.5) * scale, rng.uniform(0, 6.3), rng.uniform(0, 6.3)
        total += np.sin(u * fu * 6.283 + pu) * np.sin(v * fv * 6.283 + pv)
    return total / 5


def camo(u: np.ndarray, v: np.ndarray, base: str, scale: float, seed: int) -> np.ndarray:
    n = blotches(u, v, scale, seed)
    img = mix(fill(base, u), fill(CAMO_DARK, u), np.clip((n - 0.12) * 8, 0, 1) * 0.8)
    return mix(img, fill(CAMO_LIGHT, u), np.clip((-n - 0.2) * 8, 0, 1) * 0.55)


def hull(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Camouflage on the deck, darker green down the sides and underneath."""
    up = np.sin(angle(u))
    img = camo(u, (v - 0.34) / 0.66, CAMO, 1.35, 7)
    img = mix(img, fill(CAMO_DARK, u), np.clip(0.3 - up, 0, 1) * 0.9)
    height = np.clip(v / 0.30, 0, 1)
    plate = camo(u, height * 0.5, CAMO_DARK, 0.7, 7)
    edge = (np.abs(2 * u - 1) ** 6 + np.abs(2 * height - 1) ** 6) ** (1 / 6)
    plate = mix(plate, fill("#16301c", u), 0.25 * (1 - height) + 0.55 * np.clip((edge - 0.86) * 10, 0, 1))
    return np.where((v < 0.32)[..., None], plate, img)


def fender(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Mint on top with faint camouflage, darker down the sides, rivets along the outer edge."""
    a = angle(u)
    up = np.sin(a)
    side = np.clip(0.66 - up, 0, 1)
    img = mix(fill(MINT, u), camo(u, v, MINT_DARK, 1.3, 11), np.full_like(u, 0.20))
    img = mix(img, camo(u, v, MINT_DARK, 1.25, 5), side * 0.9)
    lip = band(up, -0.33, 0.13, 0.05)
    img = mix(img, fill(CAMO_DARK, u), lip * 0.65 + np.clip(-up - 0.5, 0, 1))
    fastener = np.hypot((np.mod(v * 6, 1) - 0.5) * 3.4, up - 0.05)
    img = mix(img, fill(CAMO_DARK, u), np.clip((0.125 - fastener) * 18, 0, 1))
    img = mix(img, fill(MINT, u), np.clip((0.085 - fastener) * 22, 0, 1))
    end = np.clip((0.026 - np.minimum(v, 1 - v)) * 48, 0, 1)
    return mix(img, mix(fill(MINT_DARK, u), fill(MINT, u), np.full_like(u, 0.63)), end)


def grille(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Mint front plate with two pairs of dark slots, the "II II" grille seen in the select screen."""
    rim = (np.abs(2 * u - 1) ** 5.5 + np.abs(2 * v - 1) ** 5.5) ** (1 / 5.5)
    img = mix(fill(MINT, u), fill(MINT_DARK, u), 0.38 * (1 - v) + 0.55 * np.clip((rim - 0.85) * 13, 0, 1))
    for c in (0.291, 0.398, 0.602, 0.709):
        slot = np.maximum(np.abs(u - c) / 0.031, np.abs(v - 0.54) / 0.26)
        img = mix(img, fill("#d4f6dc", u), np.clip((1.29 - slot) * 7, 0, 1))
        img = mix(img, fill(CAMO_DARK, u), np.clip((1.09 - slot) * 8, 0, 1))
        img = mix(img, fill(TRACK, u), np.clip((0.94 - slot) * 7, 0, 1))
    return img


def track(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    edge = np.minimum(v, 1 - v)
    return mix(fill(TRACK, u), fill("#0e1610", u), np.clip((0.18 - edge) * 6, 0, 1))


def track_side(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Side faces of the tracks: dark green with a lighter rim and a row of rivets above the road wheels."""
    radius = (np.abs(2 * u - 1) ** 5 + np.abs(2 * v - 1) ** 5) ** 0.2
    img = mix(fill("#24452c", u), fill(TRACK, u), np.clip((radius - 0.68) * 5, 0, 1))
    img = mix(img, fill("#557a5c", u), band(radius, 0.79, 0.038, 0.035) * (0.30 + 0.38 * v))
    rivets = np.hypot((np.mod(u * 8, 1) - 0.5) * 0.43, v - 0.81)
    return mix(img, fill("#d8e8d0", u), np.clip((0.025 - rivets) * 65, 0, 1) * (radius < 0.76) * 0.7)


def wheel(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Road wheel hubs: dark green discs with a pale rim of bolts, the light dots along the original's tracks, so
    their turning shows from the side."""
    a = angle(u)
    img = mix(fill(TRACK, u), fill("#557a5c", u), np.clip((v - 0.12) * 5, 0, 1))
    img = mix(img, fill("#1a2a1e", u), band(v, 0.4, 0.1, 0.04) * 0.7)
    bolt = np.hypot((np.mod(a / (2 * np.pi) * 5, 1) - 0.5) * 0.83, (v - 0.48) * 2)
    img = mix(img, fill("#dfe8d4", u), np.clip((0.12 - bolt) * 22, 0, 1))
    return mix(img, fill("#c8d4bc", u), np.clip((v - 0.75) * 12, 0, 1) * 0.8)


def pad(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    face = np.clip(np.sin(angle(u, 0)) * 0.65 + 0.48, 0, 1)
    img = mix(fill("#6e6038", u), fill(PAD, u), 0.3 + 0.7 * face)
    return mix(img, fill(TRACK, u), band(v, 0.5, 0.07, 0.06) * 0.8)


def lamp(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    rim = mix(fill(CAMO_DARK, u), fill(MINT_DARK, u), band(v, 0.19, 0.09, 0.06))
    lens = mix(fill("#e6b888", u), fill("#fff4dc", u), np.clip(0.08 + (1 - v) * np.cos(angle(u)) + 0.53 * v, 0, 1))
    return mix(rim, lens, np.clip((v - 0.35) * 35, 0, 1))


def exhaust(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    lip = band(v, 0.48, 0.15, 0.025)
    pipe = mix(fill("#557a5c", u), fill("#9aa0a8", u), 0.7 * lip + 0.16 * (1 + np.sin(angle(u))))
    return mix(pipe, fill("#0e1610", u), np.clip((v - 0.57) * 18, 0, 1))


def metal(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return mix(fill("#9aa0a8", u), fill("#e0e4ea", u), np.clip(np.sin(angle(u)), 0, 1) * 0.7)


def knob(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = mix(fill("#b4d834", u), fill("#f2ff9a", u), np.clip((v - 0.55) * 2.25, 0, 1))
    return mix(img, fill(CAMO_DARK, u), np.clip((0.24 - v) * 5, 0, 1) * 0.77)


PAINTERS: dict[str, Painter] = {
    "head": head,
    "jaw": jaw,
    "torso": torso,
    "tail": tail,
    "shoulder": shoulder,
    "arm": arm,
    "leg": leg,
    "claw": claw,
    "horn": horn,
    "ear": ear,
    "mane": mane,
    "fang": fang,
    "eye": eye,
    "hull": hull,
    "fender": fender,
    "grille": grille,
    "track": track,
    "track_side": track_side,
    "wheel": wheel,
    "pad": pad,
    "lamp": lamp,
    "metal": metal,
    "exhaust": exhaust,
    "knob": knob,
}

SIZES: dict[str, tuple[int, int]] = {
    "torso": (384, 320),
    "head": (320, 288),
    "hull": (256, 256),
    "track": (64, 64),
    "exhaust": (48, 64),
    "track_side": (256, 96),
    "fender": (128, 256),
    "shoulder": (192, 160),
    "arm": (160, 192),
    "leg": (160, 160),
    "tail": (96, 192),
    "jaw": (160, 96),
    "grille": (128, 96),
    "mane": (96, 128),
    "horn": (64, 128),
    "ear": (96, 96),
    "eye": (128, 128),
    "wheel": (96, 64),
    "claw": (64, 64),
    "fang": (32, 64),
    "pad": (32, 32),
    "lamp": (64, 64),
    "metal": (32, 32),
    "knob": (32, 32),
}

BACKGROUND = tuple(float(c) for c in hex_rgb(PURPLE))
