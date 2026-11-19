"""Chubby Chocobo's palette and painters, from the in-game Chocobo Racing model and the official model sheet.

Cream-white plumage, closed dark eyes, an orange bill and a pink thistle with green leaves. The Phat-Burner Plus has
a red frame, a brass horn and pedals, grey grips, black tyres with silver hubs and a grey engine with dark heads.
"""

from __future__ import annotations

import numpy as np

from bird import paint as bird
from chubby import plumage
from pipeline.atlas import Painter, band, fill, hex_rgb, mix

ORANGE, ORANGE_DARK, MOUTH = "#f5821c", "#c65a10", "#b0262a"
EYE = "#2b1d16"
PINK, PINK_LIGHT, PINK_DARK = "#d63c8e", "#f27fc2", "#8e1f5e"
LEAF, LEAF_DARK, TUFT = "#3f9c3a", "#1f6420", "#f6f4e8"
RED, RED_LIGHT, RED_DARK = "#d8281f", "#f05a46", "#8c1612"
BRASS, BRASS_DARK = "#e9b53c", "#9c6a14"
SILVER, SILVER_LIGHT, SILVER_DARK = "#c4c9d2", "#f0f3f7", "#7b8290"
GREY, GREY_DARK, CAP = "#c4c6cb", "#8a8e96", "#5a5d65"
TYRE, TYRE_LIGHT = "#1f1f26", "#383843"
OUTLINE = "#3b2a12"
"""Ink colour of the outline hull: the dark brown every bird racer uses."""
AO_STRENGTH = 0.15
"""Soft ambient occlusion: the original is a bright, flat cream, and stronger AO greys his belly under the wings."""


def thistle(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Pink florets: streaks along the thistle, lighter toward the tips."""
    phase = 2 * np.pi * (8 * u + 0.2 * np.sin(v * 5))
    ridges = (0.5 + 0.5 * np.cos(phase)) ** 3
    img = mix(fill(PINK_DARK, u), fill(PINK, u), 0.48 + 0.52 * ridges)
    return mix(img, fill(PINK_LIGHT, u), ridges * (0.32 + 0.52 * v))


def frame(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    up = np.sin(bird.angle(u))
    img = mix(fill(RED, u), fill(RED_LIGHT, u), np.clip(up - 0.5, 0, 1) * 0.8)
    return mix(img, fill(RED_DARK, u), np.clip(-up, 0, 1) * 0.5)


def metal(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    up = np.sin(bird.angle(u))
    img = mix(fill(SILVER, u), fill(SILVER_LIGHT, u), np.clip(up, 0, 1) * 0.7)
    return mix(img, fill(SILVER_DARK, u), np.clip(-up, 0, 1) * 0.6)


def fins(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return mix(fill("#5e6670", u), fill("#b5bac2", u), np.clip(v * 1.12, 0, 1))


def hub(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    rim = band(v, 0.13, 0.12, 0.04)
    dish = band(v, 0.50, 0.37, 0.08)
    img = mix(metal(u, v), fill("#717885", u), dish * 0.56)
    img = mix(img, fill("#edf0ed", u), rim * 0.85)
    x = (np.mod(6 * u + 0.5, 1) - 0.5) / 0.22
    vent = np.hypot(x, (v - 0.48 - x * x * 0.023) / 0.075)
    img = mix(img, fill("#e0e2de", u), np.clip((1.29 - vent) * 6, 0, 1))
    return mix(img, fill("#464d56", u), np.clip((0.97 - vent) * 7, 0, 1))


def tyre(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    centre = abs(v - 0.5)
    rubber = mix(fill("#24262c", u), fill("#494b50", u), 0.46 * band(centre, 0.30, 0.13, 0.07))
    shoulder = band(centre, 0.23, 0.03, 0.012) + band(centre, 0.397, 0.011, 0.010)
    img = mix(rubber, fill("#65656a", u), shoulder * 0.62)
    lug = band(np.mod(14 * u - centre * 3.1 + 0.36 * (v < 0.5), 1), 0.5, 0.58, 0.10)
    tread = band(centre, 0.107, 0.197, 0.022)
    return mix(img, fill("#43454c", u), lug * tread * 0.95)


def bell(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = bird.flat(BRASS, BRASS_DARK)(u, v)
    img = mix(img, fill("#ffda72", u), band(v, 0.63, 0.07, 0.025))
    return mix(img, fill("#754118", u), np.clip((v - 0.62) * 2.8, 0, 1) ** 0.65)


def socket(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = mix(metal(u, v), fill("#696f79", u), 0.49 * (v < 0.24))
    return mix(img, fill("#30323a", u), np.clip((v - 0.27) * 8, 0, 1))


def saddle(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    top = np.sin(bird.angle(u))
    img = mix(fill("#632f28", u), fill("#944d39", u), np.clip(top + 0.3, 0, 1))
    return mix(img, fill("#cd936a", u), band(top, -0.06, 0.13, 0.07) * 0.85)


def grip(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = bird.flat("#8b8a87", "#56595b")(u, v)
    ridge = band(np.mod(6 * v, 1), 0.5, 0.23, 0.13)
    return mix(img, fill("#c9c8bc", u), ridge * 0.72)


def pedal(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    up = np.sin(bird.angle(u))
    tread = np.clip(2 * up, 0, 1) * band(v, 0.5, 0.82, 0.03)
    grooves = band(np.mod(v * 4, 1), 0.5, 0.25, 0.10)
    return mix(bird.flat(BRASS, BRASS_DARK)(u, v), fill("#554740", u), tread * (0.72 + 0.28 * grooves))


def leg(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    front = np.maximum(0, np.sin(bird.angle(u)))
    img = bird.flat(ORANGE, ORANGE_DARK)(u, v)
    for y in (0.61, 0.74, 0.85):
        scale = y + 0.037 * front
        img = mix(img, fill("#c46325", u), band(v, scale, 0.020, 0.017) * front * 0.63)
        img = mix(img, fill("#ffc171", u), band(v, scale - 0.024, 0.023, 0.02) * front * 0.68)
    return img


PAINTERS: dict[str, Painter] = {
    "body": plumage.body,
    "feather": plumage.feather,
    "wing": plumage.wing,
    "beak": plumage.bill,
    "jaw": bird.jaw(ORANGE_DARK, MOUTH),
    "eye": bird.flat(EYE),
    "thistle": thistle,
    "tuft": bird.flat(TUFT),
    "leaf": bird.flat(LEAF, LEAF_DARK),
    "leg": leg,
    "pedal": pedal,
    "claw": bird.flat("#fbf8ee"),
    "frame": frame,
    "horn": bird.flat(BRASS, BRASS_DARK),
    "axle": bird.flat(CAP),
    "seat": saddle,
    "bell": bell,
    "fastener": bird.flat("#9da4ae", SILVER_DARK),
    "socket": socket,
    "rubber": bird.flat("#51433e", "#352c2a"),
    "grip": grip,
    "metal": metal,
    "engine": bird.flat(GREY, GREY_DARK),
    "fins": fins,
    "cap": bird.flat(CAP),
    "hub": hub,
    "tyre": tyre,
}

SIZES: dict[str, tuple[int, int]] = {
    "body": (512, 512),
    "feather": (256, 128),
    "frame": (256, 64),
    "beak": (128, 128),
    "thistle": (128, 128),
    "fins": (128, 128),
    "tyre": (256, 128),
    "hub": (192, 96),
    "seat": (96, 64),
    "bell": (96, 128),
    "fastener": (32, 32),
    "socket": (64, 64),
    "rubber": (32, 32),
    "wing": (256, 128),
    "jaw": (96, 96),
    "metal": (96, 64),
    "engine": (64, 64),
    "leg": (96, 96),
    "pedal": (64, 64),
    "eye": (32, 32),
    "tuft": (32, 32),
    "leaf": (32, 32),
    "claw": (32, 32),
    "horn": (32, 32),
    "axle": (32, 32),
    "grip": (32, 32),
    "cap": (32, 32),
}

BACKGROUND = tuple(float(c) for c in hex_rgb(plumage.CREAM))
