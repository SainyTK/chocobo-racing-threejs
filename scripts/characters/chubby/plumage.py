from __future__ import annotations

import numpy as np

from bird import paint as bird
from pipeline.atlas import band, fill, mix

CREAM, LIGHT, SHADE = "#fafbf5", "#ffffff", "#e3e4d8"


def stroke(u: np.ndarray, v: np.ndarray, x: float, y: float, width: float, bend: float, slope: float, weight: float) -> np.ndarray:
    t = (u - x) / width
    taper = np.clip(1 - t * t, 0, 1)
    centre = y - bend * taper + slope * t
    return taper**0.6 * band(v, centre, weight * taper, weight * 0.45)


def body(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = bird.body(CREAM, LIGHT, SHADE)(u, v)
    side = np.minimum(u, 1 - u)
    cheek = np.clip(1 - ((side - 0.393) / 0.052) ** 2 - ((v - 0.757) / 0.04) ** 2, 0, 1)
    img = mix(img, fill("#eecab5", u), cheek * 0.42)
    strokes = (
        (0.108, 0.70, 0.036, 0.021, 0.016),
        (0.153, 0.722, 0.020, 0.013, 0.011),
        (0.163, 0.667, 0.036, 0.019, 0.013),
        (0.331, 0.708, 0.027, 0.019, -0.011),
        (0.379, 0.733, 0.030, 0.015, -0.012),
        (0.082, 0.524, 0.030, 0.016, 0.013),
        (0.119, 0.548, 0.022, 0.014, 0.012),
        (0.359, 0.365, 0.028, 0.018, -0.011),
        (0.399, 0.389, 0.023, 0.014, -0.013),
    )
    for x, y, width, bend, slope in strokes:
        shade = stroke(side, v, x, y, width, bend, slope, 0.008)
        edge = stroke(side, v, x, y + 0.008, width, bend, slope, 0.010)
        img = mix(img, fill("#bcbcac", u), shade * 0.66)
        img = mix(img, fill(LIGHT, u), edge * 0.86)
    return img


def wing(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    upper = np.sin(bird.angle(u))
    img = mix(fill(CREAM, u), fill("#d9d9c9", u), np.clip(0.32 - upper, 0, 1) * 0.64)
    for x, y, width, bend, slope in (
        (0.77, 0.58, 0.135, -0.115, -0.10),
        (0.61, 0.56, 0.11, -0.10, -0.067),
        (0.455, 0.47, 0.115, -0.085, 0.015),
        (0.285, 0.45, 0.105, -0.09, 0.06),
        (0.70, 0.78, 0.15, -0.09, -0.09),
    ):
        img = mix(img, fill("#b8b9a7", u), 0.74 * stroke(u, v, x, y, width, bend, slope, 0.025))
        img = mix(img, fill(LIGHT, u), stroke(u, v, x, y - 0.025, width, bend, slope, 0.044))
    return img


def feather(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    up = np.sin(bird.angle(u))
    img = mix(fill(CREAM, u), fill("#cfceba", u), 0.55 * np.clip(0.25 - up, 0, 1))
    quill = band(u, 0.50, 0.020 + 0.018 * (1 - v), 0.012) * np.sin(np.pi * v)
    return mix(img, fill("#c1bea5", u), quill * 0.70)


def bill(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    img = bird.beak("#f5821c", "#ffb65b", "#ba5018")(u, v)
    side = np.minimum(u, 1 - u)
    nostril = np.hypot((side - 0.394) / 0.024, (v - 0.48 - 0.8 * (side - 0.394)) / 0.044)
    img = mix(img, fill("#ffd085", u), 0.75 * np.clip((1.28 - nostril) * 5, 0, 1))
    return mix(img, fill("#a55226", u), 0.85 * np.clip((0.88 - nostril) * 4, 0, 1))
