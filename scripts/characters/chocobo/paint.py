from __future__ import annotations

import numpy as np

from bird import paint as bird
from pipeline.atlas import Painter, band, fill, hex_rgb, mix

YELLOW, YELLOW_LIGHT, YELLOW_SHADE, YELLOW_TIP = "#ffb526", "#ffe477", "#f79c22", "#ffc34b"
ORANGE, ORANGE_LIGHT, ORANGE_DARK, MOUTH = "#f78524", "#ffac46", "#d36122", "#913421"
NAVY, NAVY_RING, PUPIL = "#284395", "#192948", "#10172c"
GREEN, GREEN_LIGHT, GREEN_DARK = "#279a45", "#72be5c", "#176638"
BLUE, BLUE_LIGHT, BLUE_DARK = "#326bd1", "#69a4ff", "#21458a"
WHITE, GOLD = "#f9f2df", "#ffd151"
SILVER, SILVER_LIGHT, SILVER_DARK = "#b6c4d0", "#e6edf1", "#697991"
RED, RED_DARK = "#ec4631", "#9c302a"
TYRE, TYRE_LIGHT = "#212631", "#303742"
OUTLINE = "#3b2a12"
AO_STRENGTH = 0.15


def eye(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    x, y = (u - 0.5) / 0.49, (0.5 - v) / 0.49
    img = mix(fill("#fff8e9", u), fill("#e0dce0", u), np.clip((y - 0.36) * 1.9, 0, 1))
    d = np.hypot((x - 0.105) / 0.79, (y + 0.030) / 0.88)
    img = mix(img, fill(NAVY_RING, u), np.clip((1 - d) * 65, 0, 1))
    iris = mix(fill(NAVY, u), fill("#609bdf", u), np.clip((-0.02 - y) * 1.45, 0, 1))
    img = mix(img, iris, np.clip((0.875 - d) * 60, 0, 1))
    pupil = np.hypot((x - 0.11) / 0.43, (y - 0.06) / 0.57)
    img = mix(img, fill(PUPIL, u), np.clip((1 - pupil) * 55, 0, 1))
    arc = (y + 0.33 * x * x + 0.07 * x - 0.80) * 40
    img = mix(img, fill("#70512e", u), np.clip(arc, 0, 1))
    for cx, cy, width, height in ((0.28, 0.36, 0.195, 0.16), (-0.16, -0.30, 0.076, 0.071)):
        spot = np.hypot((x - cx) / width, (y - cy) / height)
        img = mix(img, fill("#fffdf4", u), np.clip((1 - spot) * 28, 0, 1))
    return img


def beak(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = bird.beak(ORANGE, ORANGE_LIGHT, ORANGE_DARK)(u, v)
    a = bird.angle(u)
    hole = np.hypot((np.sin(a) - 0.65) / 0.105, (v - 0.31) / 0.066)
    img = mix(img, fill("#ffc664", u), np.clip((1.26 - hole) * 6, 0, 1))
    return mix(img, fill("#a95320", u), np.clip((0.96 - hole) * 8, 0, 1))


def boot(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    a = bird.angle(u)
    front = np.sin(a)
    img = mix(fill(BLUE_DARK, u), fill(BLUE, u), np.clip(v * 7, 0, 1))
    strap = v - 0.54 + 0.16 * front
    img = mix(img, fill(BLUE_DARK, u), band(strap, 0, 0.22, 0.012))
    img = mix(img, fill(BLUE_LIGHT, u), band(strap, 0.014, 0.155, 0.012))
    toe = band(np.cos(a), 0, 0.19, 0.024) * (front > 0.55) * np.clip((v - 0.07) * 17, 0, 1) * (1 - band(strap, 0, 0.23, 0.015)) * np.clip((0.80 - v) * 15, 0, 1)
    img = mix(img, fill(WHITE, u), toe)
    stud = np.hypot((front + 0.03) / 0.21, strap / 0.095)
    img = mix(img, fill("#9a6029", u), np.clip((1.07 - stud) * 18, 0, 1))
    return mix(img, fill(GOLD, u), np.clip((0.8 - stud) * 20, 0, 1))


def cuff(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return mix(fill(WHITE, u), fill(BLUE_DARK, u), np.clip((v - 0.65) * 20, 0, 1))


def metal(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    up = np.sin(bird.angle(u))
    img = mix(fill(SILVER, u), fill(SILVER_LIGHT, u), np.clip(up * 1.4, 0, 1) * 0.74)
    return mix(img, fill(SILVER_DARK, u), np.clip(-up, 0, 1) * 0.74)


def engine(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    up = np.sin(bird.angle(u))
    img = mix(fill(RED_DARK, u), fill(RED, u), np.clip(0.76 + up * 0.38, 0, 1))
    top = np.clip((up - 0.57) * 9, 0, 1)
    for start in (0.48, 0.64):
        slot = v - start - 0.05 * (1 - up)
        img = mix(img, fill("#782e31", u), band(slot, 0, 0.079, 0.012) * top)
        img = mix(img, fill("#ffc19c", u), band(slot, 0.05, 0.022, 0.008) * top)
    return img


def tyre(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    tread = band(v, 0.5, 0.52, 0.08)
    img = mix(fill("#181c25", u), fill(TYRE, u), tread)
    sweep = np.mod(11 * u - abs(v - 0.5) * 2.8, 1)
    return mix(img, fill(TYRE_LIGHT, u), band(sweep, 0.43, 0.53, 0.065) * tread)


def hub(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    spokes = np.clip((np.cos(3 * u * 2 * np.pi - 2 * v) + 0.12) * 12, 0, 1)
    img = mix(fill(BLUE_DARK, u), fill(SILVER, u), spokes)
    img = mix(img, fill(SILVER_LIGHT, u), np.clip((v - 0.81) * 20, 0, 1))
    return mix(img, fill(GOLD, u), np.clip((0.33 - v) * 19, 0, 1))


def nozzle(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = mix(fill(SILVER_DARK, u), fill(SILVER_LIGHT, u), np.clip((v - 0.53) * 27, 0, 1))
    img = mix(img, fill("#58362e", u), np.clip((v - 0.716) * 35, 0, 1))
    return mix(img, fill("#ff8e37", u), np.clip((v - 0.86) * 16, 0, 1))


PAINTERS: dict[str, Painter] = {
    "body": bird.body(YELLOW, YELLOW_LIGHT, YELLOW_SHADE),
    "feather": bird.feather(YELLOW, YELLOW_TIP),
    "beak": beak,
    "jaw": bird.jaw(ORANGE_DARK, MOUTH),
    "eye": eye,
    "scarf": bird.scarf(GREEN, GREEN_LIGHT, GREEN_DARK),
    "leg": bird.flat(ORANGE, ORANGE_DARK),
    "boot": boot,
    "cuff": cuff,
    "metal": metal,
    "rail": bird.flat(SILVER_DARK),
    "engine": engine,
    "tyre": tyre,
    "hub": hub,
    "nozzle": nozzle,
}

SIZES = {
    "body": (512, 512),
    "boot": (256, 192),
    "scarf": (256, 128),
    "engine": (192, 128),
    "eye": (192, 192),
    "beak": (192, 128),
    "feather": (128, 128),
    "metal": (128, 128),
    "tyre": (192, 96),
    "jaw": (96, 96),
    "cuff": (64, 64),
    "leg": (64, 64),
    "hub": (128, 96),
    "nozzle": (64, 96),
    "rail": (64, 64),
}

BACKGROUND = tuple(float(c) for c in hex_rgb(YELLOW))
