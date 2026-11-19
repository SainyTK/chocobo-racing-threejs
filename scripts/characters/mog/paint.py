"""Mog's palette and painters, from his Chocobo Racing in-game look; hues measured from the PS1 race view.

White fur, a pinkish red nose (between the race view's red and the select screen's magenta), a red-orange pom-pom
on a dark antenna, dark closed eyes, a blue neckerchief and dark red bat wings. The Mog-Mobile R2 has a blue deck
with a red and white panel, blue mudguards, silver metal, black grips and tyres, a copper horn with an orange bulb,
and two orange batteries with black bands and caps.

Each painter gets u (around the part) and v (along it) in [0, 1] and returns RGB. For lofts the ring angle is
a = 2 pi u - pi / 2: sin(a) points along the loft's up hint and cos(a) to its side.
"""

from __future__ import annotations

import numpy as np

from pipeline.atlas import Painter, band, fill, hex_rgb, mix

FUR, FUR_SHADE = "#eef0ff", "#dfe2f0"
"""A faintly cool white: the game's warm sun and sky light turn it into the PS1's near-neutral white (about #f5f5f2)."""
NOSE, NOSE_LIGHT, NOSE_DARK = "#d93965", "#ff96a8", "#a02c4f"
POM, POM_LIGHT, POM_DARK = "#e84138", "#ff9181", "#a72031"
EYE, MOUTH, MOUTH_DARK, ANTENNA = "#2a1820", "#90404a", "#57232f", "#3a2a2e"
SCARF, SCARF_LIGHT, SCARF_DARK = "#1a7ae8", "#58a8ff", "#0e4ea8"
WING, WING_LIGHT, WING_BONE = "#833248", "#c85669", "#6a2a40"
DECK, DECK_LIGHT, DECK_DARK = "#2452c8", "#4a7ae6", "#14307e"
PANEL, PANEL_EDGE = "#d62a2a", "#f4f4f4"
METAL, METAL_LIGHT, METAL_DARK = "#b4bcc8", "#eef2f6", "#6c7480"
TYRE, TYRE_LIGHT, GRIP = "#1e1e24", "#3a3a44", "#24242a"
HORN, HORN_LIGHT, BULB = "#c87a3a", "#f0b070", "#f08a20"
BATTERY, BATTERY_LIGHT, BATTERY_BAND = "#c86b2c", "#eda458", "#383440"
OUTLINE = "#3a2a3a"
"""Ink colour of the outline hull: the plum the procedural Mog used."""
AO_STRENGTH = 0.15
"""Soft ambient occlusion: white fur mottles grey quickly."""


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


def fur(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """White fur, a touch warmer toward the bottom of each part."""
    return mix(fill(FUR, u), fill(FUR_SHADE, u), np.clip((0.25 - v) * 3, 0, 1) * 0.5)


def face(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    cheeks = np.exp(-(((np.abs(u - 0.5) - 0.119) / 0.045) ** 2) - ((v - 0.403) / 0.061) ** 2)
    return mix(fur(u, v), fill("#f1bcb7", u), cheeks * 0.72)


def ear(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    inset = np.clip((np.sin(angle(u)) - 0.52 - 0.39 * v**2) * 5, 0, 1) * band(v, 0.49, 0.66, 0.13)
    lining = mix(fill("#d3979c", u), fill("#f1b6aa", u), v)
    return mix(fur(u, v), lining, inset)


def pom(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    base = mix(fill(POM_DARK, u), fill(POM, u), np.clip(v * 1.8, 0, 1))
    nap = np.clip((v - 0.38) * 1.35 + 0.13 * np.cos(2 * np.pi * u), 0, 1)
    return mix(base, fill(POM_LIGHT, u), nap**2 * 0.72)


def nose(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    up = np.sin(angle(u))
    base = mix(fill(NOSE, u), fill(NOSE_DARK, u), np.clip(-up, 0, 1) * 0.48)
    highlight = np.exp(-(((u - 0.405) / 0.115) ** 2) - ((v - 0.808) / 0.11) ** 2)
    return mix(base, fill(NOSE_LIGHT, u), highlight * 0.76)


def mouth(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return mix(fill(MOUTH, u), fill(MOUTH_DARK, u), np.clip((0.6 - v) * 3, 0, 1))


def scarf(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Cloth: a lighter fold along the top and a darker hem underneath."""
    return shaded(SCARF, SCARF_LIGHT, SCARF_DARK, 0.5)(u, v)


def wing(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Membrane: darker near the root (u = 0 side of each panel), lighter toward the scalloped edge."""
    sail = np.abs(np.sin(2 * np.pi * v)) ** 0.7 * (0.32 + 0.68 * u)
    return mix(fill(WING, u), fill(WING_LIGHT, u), sail * 0.83)


def deck(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Blue deck: a red panel with a white border on the top and underside, a dark rim along the sides."""
    a = angle(u)
    up, side = np.sin(a), np.cos(a)
    img = mix(fill(DECK, u), fill(DECK_LIGHT, u), np.clip(up - 0.6, 0, 1) * 0.8)
    img = mix(img, fill(DECK_DARK, u), np.clip(np.abs(side) - 0.85, 0, 1) * 5 * 0.6)
    flat_face = np.clip((np.abs(up) - 0.9) * 20, 0, 1)
    edge = band(v, 0.5, 0.56, 0.02) * band(side, 0, 1.2, 0.05)
    panel = band(v, 0.5, 0.48, 0.02) * band(side, 0, 1.0, 0.05)
    img = mix(img, fill(PANEL_EDGE, u), edge * flat_face)
    return mix(img, fill(PANEL, u), panel * flat_face)


def tyre(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Black rubber with tread blocks around the rim."""
    shoulder = np.abs(v - 0.5)
    crown = mix(fill(TYRE, u), fill(TYRE_LIGHT, u), np.clip(1 - 2.2 * shoulder, 0, 1) * 0.74)
    groove = band(np.mod(12 * u + 1.85 * shoulder, 1), 0.5, 0.18, 0.09) * band(v, 0.5, 0.52, 0.05)
    return mix(crown, fill("#222431", u), groove)


def rim(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    dish = band(v, 0.645, 0.15, 0.023)
    vents = band(np.mod(u * 4, 1), 0.5, 0.49, 0.09) * band(v, 0.636, 0.087, 0.02)
    img = mix(fill("#cad0d4", u), fill("#838e9f", u), dish)
    img = mix(img, fill("#424858", u), vents)
    return mix(img, fill("#8896a7", u), band(v, 0.95, 0.1, 0.035))


def battery(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Orange cell with a black base, a black band below the top and a black cap; lit from the front."""
    sheen = (0.5 + 0.5 * np.cos(2 * np.pi * (u - 0.13))) ** 2
    img = mix(fill(BATTERY, u), fill(BATTERY_LIGHT, u), 0.15 + 0.69 * sheen)
    shoulder = np.clip((v - 0.73) * 90, 0, 1)
    boot = np.clip((0.234 - v) * 100, 0, 1)
    img = mix(img, fill(BATTERY_BAND, u), np.maximum(boot, shoulder))
    crimp = band(v, 0.782, 0.026, 0.009) + band(v, 0.202, 0.022, 0.008)
    img = mix(img, fill("#706579", u), crimp * 0.72)
    x = np.mod(u + 0.25, 0.5) - 0.25
    stroke = np.maximum(band(x, 0, 0.087, 0.006) * band(v, 0.625, 0.018, 0.006), band(x, 0, 0.019, 0.005) * band(v, 0.625, 0.08, 0.006))
    return mix(img, fill("#895026", u), stroke * 0.72)


def horn(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Copper trumpet with a dark throat inside the bell."""
    img = shaded(HORN, HORN_LIGHT, "#8a4a1c")(u, v)
    lip = mix(img, fill(HORN_LIGHT, u), band(v, 0.676, 0.06, 0.016))
    return mix(lip, fill("#482a22", u), np.clip((v - 0.71) * 4, 0, 1) ** 0.7)


PAINTERS: dict[str, Painter] = {
    "fur": fur,
    "nose": nose,
    "pom": pom,
    "face": face,
    "ear": ear,
    "rim": rim,
    "strap": shaded("#687486", "#a7adb6", "#424455"),
    "eye": flat(EYE),
    "mouth": mouth,
    "antenna": flat(ANTENNA),
    "scarf": scarf,
    "wing": wing,
    "wing_bone": flat(WING_BONE),
    "deck": deck,
    "metal": shaded(METAL, METAL_LIGHT, METAL_DARK),
    "grip": flat(GRIP),
    "tyre": tyre,
    "horn": horn,
    "guard": shaded(DECK, DECK_LIGHT, DECK_DARK),
    "bulb": shaded(BULB, "#ffc070", "#b05a10"),
    "battery": battery,
}

SIZES: dict[str, tuple[int, int]] = {
    "face": (512, 384),
    "fur": (128, 128),
    "ear": (128, 128),
    "rim": (128, 128),
    "strap": (64, 64),
    "deck": (256, 256),
    "battery": (256, 256),
    "scarf": (128, 128),
    "wing": (128, 128),
    "nose": (128, 128),
    "pom": (128, 128),
    "metal": (128, 128),
    "tyre": (128, 64),
    "horn": (64, 64),
    "guard": (64, 64),
    "bulb": (64, 64),
    "mouth": (64, 64),
    "eye": (32, 32),
    "antenna": (32, 32),
    "wing_bone": (32, 32),
    "grip": (32, 32),
}

BACKGROUND = tuple(float(c) for c in hex_rgb(FUR))
