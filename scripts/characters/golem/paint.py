from __future__ import annotations

import numpy as np

from pipeline.atlas import Painter, band, fill, hex_rgb, mix

from .stone import stone

SHOULDER, ARM, TORSO, HEAD, HEAD_BACK = "#b9aeac", "#ab9e9c", "#a19391", "#8a7d7a", "#50413f"
HEAD_TOP = "#76696a"
FACE = "#0d0b0c"
EYE, EYE_DARK = "#ffe23a", "#b88a10"
RED, RED_DARK, RED_LIGHT = "#d62a24", "#7e1210", "#f2624a"
BLUE, BLUE_LIGHT, BLUE_DARK = "#3169a6", "#4f8ccc", "#1d4274"
TEAL, TEAL_DARK = "#3f7a7d", "#23474a"
RUBBER = "#1c1c1f"
OUTLINE = "#231c18"


def angle(u: np.ndarray) -> np.ndarray:
    return -np.pi / 2 + 2 * np.pi * u


def head(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    a = angle(u)
    forward, side = np.sin(a), np.cos(a)
    img = stone(HEAD, 3, 34, 1.0, 4.0)(u, v)
    back = stone(HEAD_BACK, 4, 22, 1.0, 4.0)(u, v)
    img = mix(img, back, np.clip((-forward - 0.22) * 2.8, 0, 1))
    teeth = 0.36 + 0.07 * np.abs(np.mod(side * 2.5 + 0.5, 1) - 0.5) * 2
    cheeks = np.clip((0.76 - np.abs(side)) * 18, 0, 1) * np.clip((forward - 0.35) * 12, 0, 1)
    face = cheeks * np.clip((v - teeth) * 50, 0, 1)
    img = mix(img, fill(HEAD_BACK, u), cheeks * band(v, teeth - 0.018, 0.04) * 0.8)
    return mix(img, fill(FACE, u), face)


def torso(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = stone(TORSO, 31, 32, 0.76)(u, v)
    return img * (0.68 + 0.32 * np.clip(v * 1.6, 0, 1))[..., None]


def eye(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = mix(fill(EYE_DARK, u), fill(EYE, u), np.clip(v * 2.8 - 0.95, 0, 1))
    return mix(img, fill("#fff7b0", u), np.clip((v - 0.76) * 4.5, 0, 1) * 0.85)


def band_paint(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = mix(fill(RED, u), fill(RED_LIGHT, u), np.clip(np.sin(angle(u)), 0, 1) * 0.35)
    thickness = np.abs(v - 0.5)
    img = mix(img, fill(RED_DARK, u), np.clip((thickness - 0.34) * 7, 0, 1))
    img = mix(img, fill(RED_LIGHT, u), band(thickness, 0.35, 0.045) * 0.7)
    stud = band(np.mod(u * 6 + 0.5 - 0.3 / (2 * np.pi) * 6, 1), 0.5, 0.12, 0.04) * band(v, 0.5, 0.3, 0.06)
    return mix(img, fill("#e6e6ea", u), stud)


def body(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    up = np.sin(angle(u))
    img = mix(fill(BLUE_DARK, u), fill(BLUE, u), np.clip(up * 0.9 + 0.74, 0, 1))
    return mix(img, fill(BLUE_LIGHT, u), np.clip(up, 0, 1) * 0.6)


def tub(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    up = np.sin(angle(u))
    panel = band(v, 0.51, 0.86, 0.03)
    img = mix(body(u, v), fill(BLUE_DARK, u), band(up, -0.05, 0.18, 0.04) * panel)
    return mix(img, fill(BLUE_LIGHT, u), band(up, 0.09, 0.07, 0.03) * panel * 0.75)


def hood(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    width = np.abs(u - 0.5)
    crease = 0.115 - 0.018 * v
    length = band(v, 0.51, 0.87, 0.03)
    img = mix(body(u, v), fill(BLUE_DARK, u), band(width, crease, 0.011, 0.004) * length)
    img = mix(img, fill(BLUE_LIGHT, u), band(width, crease - 0.009, 0.008, 0.004) * length)
    slats = sum(band(v, pos, 0.035, 0.012) for pos in (0.2, 0.33, 0.46)) * band(width, 0.069, 0.05, 0.004)
    return mix(img, fill(BLUE_DARK, u), slats * 0.87)


def grille(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = mix(fill(TEAL_DARK, u), fill(TEAL, u), np.clip(v * 2.5, 0, 1))
    slot = np.hypot(np.maximum(np.abs(v - 0.5) - 0.185, 0) * 0.37, np.abs((u - 0.5 + 0.0475) % 0.095 - 0.0475))
    middle = band(u, 0.5, 0.47, 0.006)
    img = mix(img, fill("#78a4a4", u), np.clip((0.035 - slot) * 160, 0, 1) * middle)
    img = mix(img, fill("#101c20", u), np.clip((0.025 - slot) * 180, 0, 1) * middle)
    edge = np.minimum(np.minimum(u, 1 - u), 0.37 * np.minimum(v, 1 - v))
    return mix(img, fill(TEAL_DARK, u), np.clip(1 - edge * 70, 0, 1))


def tailgate(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    edge = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v) * 0.5)
    img = mix(fill(BLUE_DARK, u), fill("#34363e", u), np.clip((edge - 0.044) * 90, 0, 1))
    img = mix(img, fill(BLUE, u), band(edge, 0.037, 0.018, 0.008))
    img = mix(img, fill("#6e727a", u), band(np.abs(u - 0.5), 0.26, 0.085, 0.01) * band(v, 0.12, 0.075, 0.015))
    plate = band(u, 0.5, 0.24, 0.012) * band(v, 0.48, 0.19, 0.015)
    return mix(img, fill("#dcdcd2", u), plate)


def tyre(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    side = np.abs(v - 0.5)
    course = np.mod(14 * u + 0.48 * (v > 0.5) + 1.3 * side, 1)
    block = band(course, 0.5, 0.72, 0.06) * band(side, 0.19, 0.35, 0.03)
    img = mix(fill("#121316", u), fill("#434348", u), block * (1 - 0.6 * side))
    img = mix(img, fill("#56565a", u), block * band(course, 0.2, 0.09, 0.04) * 0.7)
    return mix(img, fill(RUBBER, u), np.clip((side - 0.36) * 18, 0, 1))


def hub(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = mix(fill("#747881", u), fill("#c5c8cf", u), band(v, 0.23, 0.18, 0.055))
    img = mix(img, fill("#42474e", u), band(v, 0.39, 0.13, 0.04))
    around = np.mod(u * 5, 1) - 0.5
    vents = np.hypot(around / 0.29, (v - 0.48) / 0.085)
    bolts = np.hypot((np.abs(around) - 0.5) / 0.12, (v - 0.62) / 0.046)
    img = mix(img, fill("#24282e", u), np.clip((1 - vents) * 7, 0, 1))
    img = mix(img, fill("#d6d9de", u), np.clip((1 - bolts) * 5, 0, 1))
    return mix(img, fill("#b6bbc2", u), np.clip((v - 0.76) * 16, 0, 1))


def metal(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return mix(fill("#6e727a", u), fill("#c6cad0", u), np.clip(np.sin(angle(u)) * 0.5 + 0.5, 0, 1))


def seat(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    up = np.sin(angle(u))
    pad = mix(fill("#85878b", u), fill("#c3c4c2", u), np.clip(0.55 + up * 0.45, 0, 1))
    seam = np.abs(v - 0.5)
    pad = mix(pad, fill("#676b71", u), band(seam, 0.335, 0.021, 0.009))
    return mix(pad, fill("#d5d5d1", u), band(seam, 0.353, 0.013, 0.009) * 0.8)


def lamp(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = mix(fill("#74653f", u), fill("#f4df66", u), np.clip((v - 0.4) * 9, 0, 1))
    return mix(img, fill("#fffbd0", u), np.clip((v - 0.74) * 4, 0, 1))


def copper(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = mix(fill("#8a4a20", u), fill("#e09050", u), np.sin(angle(u)) * 0.35 + 0.5)
    img = mix(img, fill("#edb277", u), band(v, 0.51, 0.17, 0.06))
    return mix(img, fill("#211d21", u), np.clip((v - 0.62) * 15, 0, 1))


PAINTERS: dict[str, Painter] = {
    "head": head,
    "slab": stone(HEAD_TOP, 30, 28, 1.45, 4.4),
    "torso": torso,
    "rock": stone(TORSO, 32, 23, 1.0),
    "back": stone("#837672", 36, 24, 1.8),
    "shoulder": stone(SHOULDER, 33, 27, 0.76, 2.45),
    "arm": stone(ARM, 34, 24, 1.05),
    "fist": stone(ARM, 35, 20, 0.7),
    "eye": eye,
    "band": band_paint,
    "spike": lambda u, v: mix(fill("#b8bcc6", u), fill("#ffffff", u), np.clip(v * 1.4, 0, 1)),
    "body": body,
    "tub": tub,
    "hood": hood,
    "grille": grille,
    "tailgate": tailgate,
    "tyre": tyre,
    "hub": hub,
    "metal": metal,
    "seat": seat,
    "steering": lambda u, v: fill("#2e2622", u),
    "lamp": lamp,
    "tail_light": lambda u, v: mix(fill("#c4501c", u), fill("#ffa04a", u), np.clip(v * 2 - 0.4, 0, 1)),
    "copper": copper,
}

SIZES: dict[str, tuple[int, int]] = {
    "torso": (256, 192),
    "head": (320, 256),
    "shoulder": (256, 192),
    "rock": (192, 160),
    "back": (192, 160),
    "arm": (192, 192),
    "slab": (192, 160),
    "fist": (128, 128),
    "body": (64, 64),
    "tub": (192, 128),
    "hood": (192, 128),
    "tyre": (256, 96),
    "grille": (160, 96),
    "tailgate": (160, 96),
    "band": (128, 64),
    "eye": (64, 64),
    "hub": (128, 96),
    "spike": (32, 32),
    "metal": (32, 32),
    "seat": (64, 128),
    "steering": (32, 32),
    "lamp": (32, 32),
    "tail_light": (32, 32),
    "copper": (64, 64),
}

BACKGROUND = tuple(float(c) for c in hex_rgb(TORSO))
