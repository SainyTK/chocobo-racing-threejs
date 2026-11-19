"""Cloud's palette and one painter per skin, from his Chocobo Racing in-game look.

Bright yellow hair, pale skin, small blue eyes; a navy sleeveless top and slightly lighter navy trousers; brown
gauntlets, boots and harness; a light blue-grey pauldron; a pale grey Buster Sword with a lighter edge. The
Hardy-Daytona is dark olive green and black with chrome pipes and a red taillight.

Each painter gets u (around the part) and v (along it) in [0, 1] and returns RGB. For lofts the ring angle is
a = 2 pi u - pi / 2: sin(a) points along the loft's up hint and cos(a) to its side.
"""

from __future__ import annotations

import numpy as np

from pipeline.atlas import Painter, band, fill, hex_rgb, mix

HAIR, HAIR_ROOT, HAIR_TIP = "#f5ce48", "#ce8f2c", "#fff099"
SKIN, SKIN_SHADE, MOUTH = "#f6d2b0", "#e2ac8a", "#8a4a3a"
NAVY, NAVY_LIGHT, NAVY_DARK = "#252d5a", "#3a4682", "#161b3a"
TROUSERS, TROUSERS_DARK = "#2f3a6c", "#1d2448"
BROWN, BROWN_LIGHT, BROWN_DARK = "#4c3324", "#73513a", "#2c1d14"
STEEL, STEEL_LIGHT, STEEL_DARK = "#a3b2c4", "#dde6f0", "#66758a"
BLADE, BLADE_EDGE, BLADE_DARK = "#b7c0c9", "#eef2f5", "#7f8a96"
OLIVE, OLIVE_LIGHT, OLIVE_DARK = "#536144", "#92a076", "#303c30"
BLACK, RUBBER = "#1d1e20", "#232428"
CHROME, CHROME_LIGHT = "#9aa4ab", "#e2e8ec"
OUTLINE = "#14162a"
"""Ink colour of the outline hull: a deep navy, like the other racers' dark outlines."""


def angle(u: np.ndarray) -> np.ndarray:
    return -np.pi / 2 + 2 * np.pi * u


def head(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Face in front below the fringe, hair everywhere else. The loft's up hint is forward, its side is his left."""
    a = angle(u)
    front, side = np.sin(a), np.cos(a)
    hairline = 0.76 - 0.38 * np.abs(side) ** 2 + 0.028 * side
    face = np.clip((front - 0.03 + 0.19 * (0.4 - v)) * 30, 0, 1) * np.clip((hairline - v) * 25, 0, 1)
    face = np.maximum(face, np.clip((0.04 + 0.025 * front - v) * 50, 0, 1))
    hair = mix(fill(HAIR, u), fill(HAIR_ROOT, u), np.clip((0.55 - v) * 2, 0, 1) * 0.6)
    skin = mix(fill(SKIN, u), fill(SKIN_SHADE, u), np.clip((np.abs(side) - 0.45) * 2.5, 0, 1) * 0.6 + np.clip((0.18 - v) * 4, 0, 1) * 0.4)
    img = mix(hair, skin, face)
    # A small, firm mouth and the shadow of a nose.
    img = mix(img, fill(MOUTH, u), band(v, 0.232 + 0.027 * side - 0.23 * side**2, 0.012, 0.005) * band(side, 0.012, 0.163, 0.025) * (front > 0.8))
    img = mix(img, fill(SKIN_SHADE, u), np.clip(1 - np.hypot((v - 0.32) * 14, side * 18), 0, 1) * (front > 0.8) * 0.7)
    # Brows just under the hairline, angled down toward the nose: his usual stern look.
    for s in (-1, 1):
        y = 0.492 + 0.205 * np.abs(side)
        img = mix(img, fill("#65472a", u), band(v, y, 0.027, 0.008) * band(side, s * 0.33, 0.203, 0.032) * (front > 0.5))
    return img


def eye(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """White, a large mako-blue iris and a dark pupil, with a catch-light; v runs from the back to the front."""
    a = angle(u)
    silhouette = np.sqrt(np.maximum(0, 1 - (2 * v - 1) ** 2))
    x, y = silhouette * np.cos(a), silhouette * np.sin(a)
    radius = np.hypot((x - 0.03) / 0.60, (y + 0.09) / 0.85)
    img = mix(fill("#fee8c9", u), fill("#fff9ec", u), np.clip(0.9 - y, 0, 1))
    img = mix(img, fill("#1e3549", u), np.clip((1.06 - radius) * 16, 0, 1))
    iris = mix(fill("#2589a8", u), fill("#77dbe2", u), np.clip(-y * 1.6, 0, 1))
    img = mix(img, iris, np.clip((0.86 - radius) * 12, 0, 1))
    img = mix(img, fill("#172839", u), np.clip((0.51 - radius) * 12, 0, 1))
    img = mix(img, fill("#463632", u), np.clip((y - 0.62) * 11, 0, 1))
    return mix(img, fill("#fffcf1", u), np.clip((0.16 - np.hypot(x + 0.16, y - 0.30)) * 22, 0, 1))


def ear(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return mix(fill(SKIN, u), fill("#c38f74", u), band(v, 0.85, 0.084, 0.036) * (0.65 + 0.30 * np.sin(angle(u))))


def hair(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    a = angle(u)
    light = np.sin(a + 0.4 * (1 - v))
    img = mix(fill(HAIR_ROOT, u), fill(HAIR, u), np.clip(0.53 + light * 0.31 + 0.6 * v, 0, 1))
    ridge = band(np.cos(a), -0.16 - 0.16 * v, 0.31, 0.22) * (light > 0) * np.sin(np.pi * v) ** 0.5
    return mix(img, fill(HAIR_TIP, u), np.clip(0.57 * ridge + v**2 * 0.37, 0, 1))


def torso(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Navy sleeveless top with a turtleneck; the seat of the trousers at the bottom. Up hint is forward."""
    a = angle(u)
    front, side = np.sin(a), np.cos(a)
    img = mix(fill(NAVY, u), fill(NAVY_LIGHT, u), np.clip(front, 0, 1) * np.clip(1 - np.abs(side) * 1.2, 0, 1) * 0.35)
    img = mix(img, fill(NAVY_DARK, u), np.clip(-front, 0, 1) * 0.25)
    # The turtleneck's fold and a seam down the chest.
    img = mix(img, fill(NAVY_DARK, u), band(v, 0.84, 0.02, 0.01) * 0.8)
    img = mix(img, fill(NAVY_DARK, u), band(side, 0, 0.03, 0.01) * (front > 0) * band(v, 0.55, 0.5, 0.05) * 0.5)
    trousers = mix(fill(TROUSERS, u), fill(TROUSERS_DARK, u), np.clip(-front, 0, 1) * 0.4)
    return mix(img, trousers, np.clip((0.14 - v) * 30, 0, 1))


def arm(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Bare upper arm, then the brown gauntlet with a darker wrist guard."""
    up = np.sin(angle(u))
    skin = mix(fill(SKIN, u), fill(SKIN_SHADE, u), np.clip(-up, 0, 1) * 0.55)
    glove = mix(fill(BROWN, u), fill(BROWN_LIGHT, u), np.clip(up, 0, 1) * 0.4)
    glove = mix(glove, fill(BROWN_DARK, u), band(v, 0.84, 0.16, 0.02) * 0.7)
    glove = mix(glove, fill(BROWN_LIGHT, u), band(v, 0.6, 0.03, 0.01) * 0.8)
    return mix(skin, glove, np.clip((v - 0.56) * 30, 0, 1))


def glove(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    up = np.sin(angle(u))
    img = mix(fill(BROWN, u), fill(BROWN_LIGHT, u), np.clip(up, 0, 1) * 0.4)
    # Knuckle creases across the fist.
    return mix(img, fill(BROWN_DARK, u), band(np.mod(u * 8, 1), 0.5, 0.08, 0.03) * band(v, 0.75, 0.2, 0.05) * 0.5)


def pauldron(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = mix(fill("#839bac", u), fill("#d2e1e6", u), np.clip(0.35 + 0.32 * np.cos(2 * np.pi * u) + v * 0.5, 0, 1))
    img = mix(img, fill("#536578", u), band(v, 0.38, 0.14, 0.015))
    return mix(img, fill("#d2dce2", u), band(v, 0.47, 0.016, 0.009))


def strap(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = mix(fill(BROWN, u), fill(BROWN_LIGHT, u), np.clip(np.sin(angle(u)), 0, 1) * 0.3)
    return mix(img, fill(BROWN_DARK, u), band(np.mod(v * 10, 1), 0.5, 0.06, 0.02) * 0.4)


def belt(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Brown belt with a silver buckle in front. Up hint is forward."""
    front, side = np.sin(angle(u)), np.cos(angle(u))
    img = fill(BROWN, u)
    return mix(img, fill(STEEL_LIGHT, u), (front > 0.9) * band(side, 0, 0.16, 0.03))


def trousers(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    up = np.sin(angle(u))
    img = mix(fill(TROUSERS, u), fill(TROUSERS_DARK, u), np.clip(-up, 0, 1) * 0.5)
    # Folds where the baggy trousers bunch at the knee.
    return mix(img, fill(TROUSERS_DARK, u), band(np.mod(u * 5 + v * 3, 1), 0.5, 0.08, 0.04) * band(v, 0.5, 0.2, 0.06) * 0.5)


def boot(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    side = np.cos(angle(u))
    up = np.sin(angle(u))
    img = mix(fill(BROWN, u), fill(BROWN_LIGHT, u), np.clip(side, 0, 1) * 0.25)
    img = mix(img, fill(BROWN_LIGHT, u), np.clip((0.12 - v) * 20, 0, 1) * 0.6)
    # The sole: a dark strip under the foot.
    return mix(img, fill(BROWN_DARK, u), np.clip((-up - 0.55) * 4, 0, 1) * np.clip((v - 0.4) * 6, 0, 1))


def blade(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    plane = mix(fill("#93a7b3", u), fill("#d1dade", u), np.clip(0.44 + 0.45 * u - 0.23 * v, 0, 1))
    bevel = mix(fill("#e4e9df", u), fill("#faf9ee", u), np.clip(0.3 + 0.8 * v, 0, 1))
    img = mix(plane, bevel, np.clip((0.178 - u) * 200, 0, 1))
    img = mix(img, fill("#677d8b", u), band(u, 0.89, 0.012, 0.005))
    img = mix(img, fill("#e6ebec", u), np.clip((u - 0.944) * 80, 0, 1))
    for h in (0.093, 0.169):
        r = np.hypot((u - 0.63) / 0.083, (v - h) / 0.022)
        img = mix(img, fill("#e7e1ce", u), np.clip((1.26 - r) * 8, 0, 1))
        img = mix(img, fill("#344553", u), np.clip((1.04 - r) * 9, 0, 1))
        img = mix(img, fill("#1e2931", u), np.clip((0.74 - r) * 7, 0, 1))
    return img


def hilt(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return mix(fill("#5c636c", u), fill("#9aa3ad", u), np.clip(np.sin(angle(u)), 0, 1) * 0.5)


def grip(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return mix(fill("#3a2a20", u), fill("#5a4232", u), band(np.mod(v * 6 + u, 1), 0.5, 0.25, 0.08))


def tyre(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    r = np.minimum(v, 1 - v)
    tread = np.mod(18 * u - 2.7 * np.abs(v - 0.5), 1)
    img = mix(fill("#32343a", u), fill("#202327", u), band(tread, 0.50, 0.09, 0.03) * np.clip((r - 0.30) * 22, 0, 1))
    img = mix(img, fill("#495059", u), band(r, 0.287, 0.005, 0.003))
    alloy = mix(fill("#687983", u), fill("#c4cccd", u), band(r, 0.218, 0.013, 0.006))
    spokes = np.mod(5 * u - 1.20 * r, 1)
    well = mix(fill("#222a2e", u), fill("#465056", u), band(r, 0.16, 0.02, 0.003))
    well = mix(well, fill("#8c999d", u), band(spokes, 0.5, 0.14, 0.025))
    well = mix(well, fill("#bcc6c6", u), band(spokes, 0.39, 0.023, 0.014))
    alloy = mix(alloy, well, band(r, 0.133, 0.058, 0.004))
    alloy = mix(alloy, fill("#333e44", u), band(r, 0.058, 0.008, 0.004))
    return mix(img, alloy, np.clip((0.247 - r) * 170, 0, 1))


def lamp(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = mix(fill("#e7c576", u), fill("#fff1bb", u), band(v, 0.60, 0.23, 0.06))
    return mix(img, fill("#b2986a", u), band(np.mod(u * 8, 1), 0.5, 0.05, 0.04) * 0.36)


def exhaust(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = mix(fill("#536069", u), fill("#a2abb0", u), (0.5 + 0.5 * np.cos(2 * np.pi * u)) ** 3)
    img = mix(img, fill("#414a4e", u), band(v, 0.58, 0.018, 0.005) + band(v, 0.16, 0.014, 0.005))
    img = mix(img, fill("#c2c9c8", u), band(v, 0.763, 0.036, 0.009))
    return mix(img, fill("#1c2024", u), np.clip((v - 0.814) * 55, 0, 1))


def ribbed(base: str, light: str, dark: str, ribs: float):
    """Olive bodywork with ridges across its length, lighter on top."""

    def painter(u: np.ndarray, v: np.ndarray) -> np.ndarray:
        up = np.sin(angle(u))
        img = mix(fill(base, u), fill(light, u), np.clip(up, 0, 1) * 0.35)
        img = mix(img, fill(dark, u), np.clip(-up, 0, 1) * 0.45)
        return mix(img, fill(dark, u), band(np.mod(v * ribs, 1), 0.5, 0.12, 0.04) * 0.6)

    return painter


def tank(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    a = angle(u)
    up, side = np.sin(a), np.cos(a)
    img = mix(fill(OLIVE, u), fill(OLIVE_LIGHT, u), np.clip(up, 0, 1) * 0.5)
    img = mix(img, fill(OLIVE_DARK, u), np.clip(-up, 0, 1) * 0.5)
    return mix(img, fill(BLACK, u), band(up, 0.05, 0.25, 0.04) * (np.abs(side) > 0.5) * band(v, 0.5, 0.6, 0.06))


def seat(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    up = np.sin(angle(u))
    img = mix(fill(BLACK, u), fill("#3a3b40", u), np.clip(up, 0, 1) * 0.5)
    return mix(img, fill("#4a4b50", u), band(up, 0.55, 0.04, 0.02))


def engine(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    up = np.sin(angle(u))
    img = mix(fill("#3c4043", u), fill("#62686c", u), np.clip(up, 0, 1) * 0.5)
    # Cooling fins along the cylinders and an olive side cover.
    img = mix(img, fill("#1f2224", u), band(np.mod(up * 6, 1), 0.5, 0.2, 0.06) * (np.abs(np.cos(angle(u))) > 0.5) * 0.6)
    return mix(img, fill(OLIVE_DARK, u), band(v, 0.62, 0.3, 0.04) * band(up, -0.25, 0.5, 0.06))


def gearcase(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = mix(fill("#657078", u), fill("#9fabae", u), band(v, 0.71, 0.035, 0.012))
    fasteners = band(v, 0.77, 0.022, 0.012) * band(np.mod(u * 6, 1), 0.5, 0.065, 0.025)
    return mix(img, fill("#39434a", u), fasteners)


def cylinder(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return mix(fill("#333d40", u), fill("#939e9d", u), band(np.mod(v * 5, 1), 0.64, 0.13, 0.06))


def metal(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return mix(fill("#25282a", u), fill("#4d5256", u), np.clip(np.sin(angle(u)), 0, 1) * 0.6)


def chrome(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    up = np.sin(angle(u))
    img = mix(fill(CHROME, u), fill(CHROME_LIGHT, u), band(up, 0.6, 0.35, 0.1))
    return mix(img, fill("#5d666d", u), np.clip(-up, 0, 1) * 0.6)


def panel(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    up = np.sin(angle(u))
    return mix(mix(fill(OLIVE, u), fill(OLIVE_LIGHT, u), np.clip(up, 0, 1) * 0.3), fill(OLIVE_DARK, u), np.clip(-up, 0, 1) * 0.5)


def light(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return mix(fill("#c81e24", u), fill("#ff896e", u), band(v, 0.63, 0.18, 0.08) * (0.68 + 0.16 * np.cos(12 * np.pi * u)))


PAINTERS: dict[str, Painter] = {
    "head": head,
    "eye": eye,
    "ear": ear,
    "skin": lambda u, v: fill(SKIN, u),
    "lamp": lamp,
    "exhaust": exhaust,
    "hair": hair,
    "torso": torso,
    "arm": arm,
    "glove": glove,
    "pauldron": pauldron,
    "strap": strap,
    "belt": belt,
    "trousers": trousers,
    "boot": boot,
    "blade": blade,
    "hilt": hilt,
    "grip": grip,
    "tyre": tyre,
    "fender": ribbed(OLIVE, OLIVE_LIGHT, OLIVE_DARK, 9),
    "cowl": panel,
    "tank": tank,
    "seat": seat,
    "engine": engine,
    "cylinder": cylinder,
    "case": gearcase,
    "metal": metal,
    "chrome": chrome,
    "panel": panel,
    "light": light,
}

SIZES: dict[str, tuple[int, int]] = {
    "head": (384, 320),
    "hair": (128, 192),
    "torso": (256, 256),
    "blade": (128, 320),
    "tyre": (256, 160),
    "trousers": (160, 192),
    "arm": (128, 192),
    "cowl": (160, 160),
    "fender": (128, 192),
    "tank": (160, 128),
    "engine": (160, 128),
    "cylinder": (64, 64),
    "case": (96, 64),
    "boot": (128, 128),
    "eye": (96, 96),
    "ear": (64, 64),
    "skin": (32, 32),
    "lamp": (96, 48),
    "exhaust": (96, 96),
    "glove": (96, 96),
    "pauldron": (96, 96),
    "strap": (64, 128),
    "belt": (128, 64),
    "seat": (128, 96),
    "panel": (96, 96),
    "hilt": (64, 64),
    "grip": (64, 64),
    "metal": (64, 64),
    "chrome": (64, 96),
    "light": (64, 64),
}

BACKGROUND = tuple(float(c) for c in hex_rgb(NAVY))
