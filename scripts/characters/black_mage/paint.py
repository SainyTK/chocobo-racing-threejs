"""Black Magician's palette and painters, from his Chocobo Racing in-game look; hues measured from the PS1 frames.

An orange straw hat, darker under the brim; a black face with yellow eyes that glow; a purple collar, capelet and cape
with soft cloth folds and a darker lining; a tunic in cyan and pale yellow vertical stripes, each stripe a puffed pleat;
orange gloves and deeper orange legs and shoes; a dark brown wooden staff with grain; and a cool white cloud, blue-grey
in its shade.

Each painter gets u (around the part) and v (along it) in [0, 1] and returns RGB. For lofts the ring angle is
a = 2 pi u - pi / 2: sin(a) points along the loft's up hint and cos(a) to its side.
"""

from __future__ import annotations

import math

import numpy as np

from pipeline.atlas import Painter, fill, hex_rgb, mix, value_noise

from .model import HAT_PROFILE, cape_phase

HAT, HAT_LIGHT, HAT_UNDER = "#d49a3e", "#eabd68", "#82561a"
"""Straw ochre, between the select screen's orange (#ffa11b, hue 35) and the race view's ochre (#a2812a, hue 43) and
nearer the race view; the brim's underside is in its own shadow."""
FACE, EYE, EYE_HOT = "#140f0d", "#ffd02a", "#fff3a0"
ROBE, ROBE_LIGHT, ROBE_DARK, LINING = "#5236c0", "#7058de", "#30207a", "#25104e"
"""Purple measured at hue 257 to 259 in the select screen (#4921b1) and the race view (#4210a8)."""
CYAN, CYAN_DARK, STRIPE_YELLOW, STRIPE_YELLOW_DARK = "#08a8ea", "#05679c", "#f6f08a", "#b0a64a"
"""The tunic's stripes as the podium shows them (#00b0f0 and #f5f285)."""
GLOVE, BOOT, LEATHER_DARK = "#f0951e", "#ee6412", "#a04408"
WOOD, WOOD_LIGHT, WOOD_DARK = "#6e2c14", "#a2502a", "#3e160a"
CLOUD, CLOUD_SHADE = "#e6ecff", "#a8b6e2"
"""A faintly cool white, as for Mog: the game's warm light turns pure white cream."""
OUTLINE = "#1c1430"
"""Ink colour of the outline hull: a deep plum that suits the purple robe and the orange hat."""
AO_STRENGTH = 0.25
GLOW = {"eye": 1.0, "cloud": 0.1}
"""Skins that also light themselves, and how strongly: his eyes glow in the shadow of the brim, and the magic cloud
keeps a soft light of its own, so its shaded side reads pale blue-white from the chase camera as in the original."""
STRIPES = 22
"""Stripes around the tunic, alternating cyan and yellow; the podium shows five or six across the front."""


def angle(u: np.ndarray) -> np.ndarray:
    return -np.pi / 2 + 2 * np.pi * u


def hat_marks() -> tuple[float, float]:
    """Where the brim's rim and the cone start along the hat's profile, as fractions of its length."""
    pts = [np.array(p) for p in HAT_PROFILE]
    lengths = np.cumsum([0.0] + [float(np.linalg.norm(b - a)) for a, b in zip(pts, pts[1:], strict=False)])
    total = lengths[-1]
    return lengths[5] / total, lengths[10] / total


def hat(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Rough woven straw: coarse fibres running out across the brim and up the cone, a plait of rings, darker tufts
    toward the ragged rim and under the brim, a crease where the cone meets the brim, and paler toward the tip."""
    rim, cone = hat_marks()
    drift = value_noise(u, v, 13, 40, 5) - 0.5
    strand = u + 0.009 * drift
    fibre = value_noise(strand, v, 137, 41, 6)
    bundle = value_noise(strand, v, 35, 42, 6)
    course = 34 * v + 0.42 * drift + 0.15 * np.sin(math.tau * 3 * u)
    lap = (0.5 + 0.5 * np.cos(math.tau * course)) ** 4
    twist = (0.5 + 0.5 * np.cos(math.tau * (57 * strand + 0.55 * course))) ** 2
    edge = np.exp(-(((v - rim) / 0.073) ** 2))
    img = mix(fill(HAT, u), fill(HAT_LIGHT, u), 0.33 * fibre**2 + 0.20 * bundle + 0.12 * np.clip((v - cone) / (1 - cone), 0, 1))
    img = mix(img, fill(HAT_UNDER, u), 0.32 * (1 - bundle) ** 2 + (1 - edge) * lap * (0.09 + 0.21 * twist))
    cut = np.cos(math.tau * (101 * strand + 0.6 * bundle + 2 * v))
    stubble = np.clip((0.74 - fibre) * 2, 0, 1) * edge
    under = np.clip((rim - v) * 36, 0, 1) * (1 - 0.32 * v / rim)
    img = mix(img, fill(HAT_UNDER, u), np.clip(under + stubble * (0.43 + 0.26 * cut), 0, 1))
    img = mix(img, fill(HAT_LIGHT, u), edge * np.clip(-cut, 0, 1) ** 3 * (0.24 + 0.40 * bundle))
    recess = np.exp(-(((v - cone) / 0.010) ** 2))
    binding = np.exp(-(((v - cone - 0.013) / 0.013) ** 4))
    braid = 0.5 + 0.5 * np.cos(math.tau * (35 * u + 18 * np.abs(v - cone - 0.013)))
    img = mix(img, fill(HAT_UNDER, u), 0.45 * recess + binding * (0.28 + 0.20 * braid))
    return mix(img, fill(HAT_LIGHT, u), binding * (1 - braid) ** 2 * 0.48)


def face(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return mix(fill(FACE, u), fill("#2a2024", u), np.clip(np.sin(angle(u)), 0, 1) * np.clip(v - 0.5, 0, 1) * 0.6)


def eye(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Yellow, hottest in the middle of the front."""
    return mix(fill(EYE, u), fill(EYE_HOT, u), np.clip((v - 0.6) * 3, 0, 1))


def cape(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    phase = cape_phase(u, v)
    ridge = 0.5 + 0.5 * np.cos(phase + 0.27)
    rolled_edge = np.exp(-(((v - 0.960) / 0.025) ** 2))
    hem_shadow = np.exp(-(((v - 0.918) / 0.022) ** 2))
    img = mix(fill(ROBE, u), fill(ROBE_DARK, u), 0.49 * (1 - ridge) ** 2 + 0.18 * hem_shadow + 0.16 * v)
    return mix(img, fill(ROBE_LIGHT, u), 0.23 * ridge**2 + rolled_edge * (0.10 + 0.17 * ridge))


def robe(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """The collar roll and capelet: purple, lighter where it faces the sky, with shallow folds round the capelet."""
    fold = np.sin(u * 2 * math.pi * 14) * 0.5 + 0.5
    img = mix(fill(ROBE, u), fill(ROBE_DARK, u), (1 - fold) * 0.3)
    return mix(img, fill(ROBE_LIGHT, u), np.clip(np.sin(angle(u)), 0, 1) * 0.25)


def tunic(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Vertical stripes, cyan and pale yellow in turn; each stripe is a puffed pleat, darker at its seams, and the
    tunic gathers into tight folds at the hips (v = 0)."""
    k = u * STRIPES + (0.12 + 0.13 * (1 - v) ** 3) * np.sin(math.tau * (3 * u + 0.21 * v))
    across = np.mod(k, 1)
    cyan = np.mod(np.floor(k), 2) == 0
    base = np.where(cyan[..., None], fill(CYAN, u), fill(STRIPE_YELLOW, u))
    dark = np.where(cyan[..., None], fill(CYAN_DARK, u), fill(STRIPE_YELLOW_DARK, u))
    seam = (np.abs(across - 0.5) * 2) ** 3
    gather = np.clip((0.22 - v) * 5, 0, 1)
    dart = np.exp(-(((across - 0.32) / 0.16) ** 2)) * (1 - v) ** 2
    return mix(base, dark, np.clip(seam * 0.48 + gather * 0.38 + dart * 0.4, 0, 1))


def leather(base: str) -> Painter:
    """Gloves and shoes: one orange, a little darker underneath."""

    def painter(u: np.ndarray, v: np.ndarray) -> np.ndarray:
        return mix(fill(base, u), fill(LEATHER_DARK, u), np.clip(-np.sin(angle(u)), 0, 1) * 0.35)

    return painter


def wood(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Dark brown wood with long grain lines and a few lighter streaks."""
    slip = u + 0.18 * value_noise(u, v, 4, 51, 5) + 0.19 * v
    grain = value_noise(slip, v, 12, 52, 3)
    vein = (0.5 + 0.5 * np.cos(math.tau * (6 * slip + 0.48 * grain))) ** 5
    img = mix(fill(WOOD, u), fill(WOOD_DARK, u), 0.44 * vein + 0.24 * (1 - grain))
    return mix(img, fill(WOOD_LIGHT, u), 0.55 * grain**2 * (1 - vein))


def cloud(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Cool white, softly mottled, blue-grey in the shade underneath each puff (v = 0 is its bottom)."""
    billow = value_noise(u, v, 5, 61, 3) - 0.5
    shade = np.clip((0.64 - v + 0.13 * billow) / 0.54, 0, 1)
    return mix(fill(CLOUD, u), fill(CLOUD_SHADE, u), 0.83 * shade**2 * (3 - 2 * shade))


PAINTERS: dict[str, Painter] = {
    "hat": hat,
    "face": face,
    "eye": eye,
    "robe": robe,
    "cape": cape,
    "lining": lambda u, v: fill(LINING, u),
    "tunic": tunic,
    "glove": leather(GLOVE),
    "boot": leather(BOOT),
    "wood": wood,
    "cloud": cloud,
}

SIZES: dict[str, tuple[int, int]] = {
    "hat": (512, 384),
    "tunic": (384, 192),
    "cloud": (256, 256),
    "robe": (256, 128),
    "cape": (256, 128),
    "wood": (128, 256),
    "face": (128, 128),
    "glove": (128, 64),
    "boot": (64, 64),
    "lining": (32, 32),
    "eye": (64, 64),
}

BACKGROUND = tuple(float(c) for c in hex_rgb(ROBE))
