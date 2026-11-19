"""White Mage's palette and painters, from her Chocobo Racing in-game look; hues measured from the PS1 frames.

Magenta hair with strands, pink-peach skin with pink cheeks, big green eyes, a white robe, sleeves and cowl with red
triangle trim, a gold pendant, cream boots with brown cuffs and red shoes, a gold staff with a blue orb, and a blue
hair tie with a green tuft. The Cosmic Carpet has a white field with yellow side triangles split by green lines, a
thin purple line and a thick red border on top, and a darker red underside.

Each painter gets u (around the part) and v (along it) in [0, 1] and returns RGB. For lofts the ring angle is
a = 2 pi u - pi / 2: sin(a) points along the loft's up hint and cos(a) to its side.
"""

from __future__ import annotations

import numpy as np

from pipeline.atlas import Painter, band, fill, hex_rgb, mix, value_noise

from .model import CARPET_POWER, HAIR_LOBES

HAIR, HAIR_LIGHT, HAIR_DARK, HAIR_SHADE, HAIR_INSIDE = "#f03aa8", "#ff7ccd", "#a8186a", "#6c1a44", "#40142a"
SKIN, SKIN_SHADE, CHEEK = "#ffece8", "#f4c4bc", "#ff8aa4"
LASH, IRIS, IRIS_DARK, PUPIL = "#3a1a28", "#3cbc5c", "#167a36", "#0c3418"
MOUTH, MOUTH_DARK = "#b83a54", "#5a1028"
WHITE, WHITE_SHADE, WHITE_FOLD = "#eef0ff", "#d4d8ec", "#bcc0d8"
"""A faintly cool white: the game's warm sun and sky light turn it into the PS1's near-neutral white."""
TRIM, TRIM_DARK = "#d81a24", "#9a0c14"
GOLD, GOLD_LIGHT, GOLD_DARK = "#d8a838", "#ffe08a", "#8a5a14"
ORB, ORB_LIGHT, ORB_DARK = "#3a8cf0", "#b8e0ff", "#163e9a"
BOOT, BOOT_SHADE, CUFF = "#f4ecd8", "#d8ccb0", "#9a5a2a"
SHOE, SHOE_LIGHT = "#d4202a", "#f06058"
TUFT, TUFT_LIGHT = "#5cc43a", "#d0f4a8"
FIELD, FIELD_SHADE, SIDE, SIDE_SHADE = "#f8f6ee", "#e6e0d0", "#f4d634", "#e0b020"
LINE, PURPLE, BORDER, BORDER_DARK, UNDER = "#3aa040", "#7a3aa8", "#e0262e", "#a01420", "#b02a44"
OUTLINE = "#3a2230"
"""Ink colour of the outline hull: the plum the procedural White Mage used."""
AO_STRENGTH = 0.18
"""Soft ambient occlusion: the white robe mottles grey quickly."""


def angle(u: np.ndarray) -> np.ndarray:
    return -np.pi / 2 + 2 * np.pi * u


def shaded(base: str, light: str, dark: str, k: float = 0.6) -> Painter:
    """One colour, lighter on top (toward the up hint) and darker underneath."""

    def painter(u: np.ndarray, v: np.ndarray) -> np.ndarray:
        up = np.sin(angle(u))
        img = mix(fill(base, u), fill(light, u), np.clip(up - 0.3, 0, 1) * k)
        return mix(img, fill(dark, u), np.clip(-up, 0, 1) * k)

    return painter


def strands(u: np.ndarray, v: np.ndarray, count: int) -> np.ndarray:
    """Hair strands running along v: lighter crests between darker grooves, varying in width round u."""
    wobble = 0.04 * np.sin(2 * np.pi * (3 * u) + v * 5)
    s = np.abs(np.sin(np.pi * count * (u + wobble)))
    fine = np.abs(np.sin(np.pi * count * 3 * (u + wobble * 1.6) + 1.3))
    return 0.65 * s**0.6 + 0.35 * fine


def hair(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """The bob. v runs from the crown (0) to the lower edge (0.5) outside and back up inside (0.5 to 1). Strands run
    down from the crown; the ends are darker and the inside darker still."""
    out = v < 0.5
    down = np.where(out, v * 2, 1.0)
    azimuth = 2 * np.pi * u
    back = np.clip(0.27 + 0.83 * np.cos(azimuth), 0, 1)
    flow = u + 0.08 * (1 - down) ** 2 + 0.015 * np.sin(2 * azimuth + down * 3)
    blade = 0.5 + 0.5 * np.cos(2 * np.pi * HAIR_LOBES * flow)
    fibre = strands(flow, down, 22)
    img = mix(fill(HAIR_DARK, u), fill(HAIR, u), 0.65 + 0.24 * blade + 0.11 * fibre)
    gloss_height = 0.44 + 0.13 * np.sin(azimuth + 0.55) + 0.045 * blade
    gloss = np.exp(-(((down - gloss_height) / (0.07 + 0.07 * blade)) ** 2))
    img = mix(img, fill(HAIR_LIGHT, u), gloss * (0.13 + 0.54 * blade**1.6) * (0.86 + 0.14 * fibre))
    shadow_depth = np.clip((down - 0.44 - 0.12 * blade) * 2.65, 0, 1)
    img = mix(img, fill(HAIR_DARK, u), shadow_depth * (0.24 + 0.24 * (1 - blade)))
    img = mix(img, fill(HAIR_SHADE, u), shadow_depth * back * (0.97 - 0.28 * blade))
    img = mix(img, fill(HAIR_INSIDE, u), np.clip((down - 0.82) * 5, 0, 1) * back * 0.44)
    return np.where(out[..., None], img, mix(fill(HAIR_INSIDE, u), fill(HAIR_DARK, u), np.clip((1 - v) * 3, 0, 1) * 0.5))


def lock(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """A lock of hair: strands along it, lighter at the root, darker at the tip."""
    groove = strands(u, v, 6)
    img = mix(fill(HAIR_DARK, u), fill(HAIR, u), 0.55 + 0.45 * groove)
    img = mix(img, fill(HAIR_LIGHT, u), np.clip(0.5 - v, 0, 1) * groove * 0.6)
    return mix(img, fill(HAIR_DARK, u), np.clip((v - 0.7) * 2, 0, 1) * 0.35)


def skin(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """The skull: skin with pink cheeks below the eyes. Its up hint is forward and its side is her left."""
    a = angle(u)
    front, side = np.sin(a), np.cos(a)
    img = mix(fill(SKIN, u), fill(SKIN_SHADE, u), np.clip((np.abs(side) - 0.6) * 2, 0, 1) * 0.5 + np.clip((0.15 - v) * 4, 0, 1) * 0.4)
    cheek = np.exp(-(((np.abs(side) - 0.55) / 0.24) ** 2) - ((v - 0.267) / 0.081) ** 2)
    img = mix(img, fill(CHEEK, u), cheek * (front > 0) * 0.68)
    across = (np.abs(side) - 0.405) / 0.158
    arch = 0.52 + 0.026 * (1 - across**2) - 0.011 * across
    thickness = np.clip(1 - across**2, 0, 1) ** 0.65 * 0.016
    brow = np.clip((thickness - np.abs(v - arch)) * 230, 0, 1)
    return mix(img, fill(HAIR_SHADE, u), brow * (front > 0) * 0.9)


def eye(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """A big anime eye seen from the front: white, a tall green iris darker at the top, a dark pupil, two catch-lights
    and a dark lash line along the top. v runs from the back (0) to the front (1) of the lens; (x, y) is the point's
    place across the eye as the camera sees it, from -1 to 1, with y up."""
    a = angle(u)
    r = np.sqrt(np.clip(1 - (2 * np.maximum(v, 0.5) - 1) ** 2, 0, 1))
    x, y = np.cos(a) * r, np.sin(a) * r
    img = mix(fill("#fffaf3", u), fill(WHITE_SHADE, u), np.clip(y - 0.15, 0, 1) * 0.62)
    iris = np.hypot(x / 0.69, (y + 0.04) / 0.93)
    img = mix(img, fill(PUPIL, u), np.clip((1 - iris) * 24, 0, 1))
    green = mix(fill(IRIS, u), fill(IRIS_DARK, u), np.clip(0.43 + 0.86 * y, 0, 1))
    bounce = np.exp(-(((iris - 0.68) / 0.23) ** 2)) * np.clip(-y * 2.6, 0, 1)
    green = mix(green, fill("#a2e477", u), 0.85 * bounce)
    img = mix(img, green, np.clip((0.86 - iris) * 17, 0, 1))
    pupil = np.hypot(x / 0.33, (y - 0.08) / 0.53)
    img = mix(img, fill(PUPIL, u), np.clip((1 - pupil) * 17, 0, 1))
    for cx, cy, size in ((0.21, 0.27, 0.197), (-0.16, -0.44, 0.075)):
        img = mix(img, fill("#ffffff", u), np.clip((size - np.hypot(x - cx, y - cy)) * 34, 0, 1))
    lash = np.clip((y - 0.67 + 0.28 * x**2) * 19, 0, 1)
    return mix(img, fill(LASH, u), np.maximum(lash, (v < 0.5) * 1.0))


def mouth(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """The smile: dark at its middle, pinker toward the corners."""
    return mix(fill(MOUTH_DARK, u), fill(MOUTH, u), np.clip(np.abs(v - 0.5) * 3, 0, 1))


def zigzag(x: np.ndarray, count: int) -> np.ndarray:
    """A triangle wave between 0 and 1 with `count` teeth round x in [0, 1]."""
    return np.abs(np.mod(x * count, 1) - 0.5) * 2


def cloth(u: np.ndarray, v: np.ndarray, folds: int) -> np.ndarray:
    """White cloth: soft vertical folds and a fine weave, a little darker underneath."""
    gather = value_noise(u, v, folds, folds, rows=2)
    phase = 2 * np.pi * folds * u + 1.4 * np.sin(angle(u) + 1.8 * v) + 1.1 * v
    valley = (0.5 + 0.5 * np.cos(phase)) ** 3.5
    return mix(fill(WHITE, u), fill(WHITE_FOLD, u), valley * (0.18 + 0.38 * gather))


def robe(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """The robe, with the red trim along the hem: a red band with triangles rising into the white. At the back the hem
    is tucked under her, so only a thin line of red shows, as in the PS1's chase view. The up hint is forward."""
    img = cloth(u, v, 9)
    front = np.clip(np.sin(angle(u)) + 0.6, 0, 1)
    teeth = (0.13 + 0.12 * (1 - zigzag(u, 16))) * (0.25 + 0.75 * front)
    trim = np.clip((teeth - v) * 80, 0, 1)
    return mix(img, mix(fill(TRIM, u), fill(TRIM_DARK, u), np.clip((0.04 - v) * 20, 0, 1)), trim)


def sleeve(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """A bell sleeve, with the red trim at the cuff's edge (triangles pointing back up the sleeve)."""
    img = cloth(u, v, 5)
    teeth = 0.8 - 0.08 * (1 - zigzag(u, 8))
    trim = np.clip((v - teeth) * 80, 0, 1) * np.clip((0.93 - v) * 80, 0, 1)
    img = mix(img, fill(TRIM, u), trim)
    # Past the red edge the cloth rolls in round the wrist: the white inside of the sleeve, a little shaded.
    return mix(img, fill(WHITE_SHADE, u), np.clip((v - 0.93) * 80, 0, 1))


def cowl(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """The thick cowl: white with grey folds round the neck."""
    a = angle(u)
    img = mix(fill(WHITE, u), fill(WHITE_SHADE, u), np.clip(-np.sin(a), 0, 1) * 0.7)
    folds = np.abs(np.sin(2 * np.pi * (v * 7 + 0.15 * np.sin(a))))
    return mix(img, fill(WHITE_FOLD, u), np.clip(0.3 - folds, 0, 1) * 1.5)


def ball(base: str, light: str, dark: str) -> Painter:
    """A shiny ball with a highlight on top and a darker underside."""

    def painter(u: np.ndarray, v: np.ndarray) -> np.ndarray:
        up = np.sin(angle(u))
        img = mix(fill(base, u), fill(dark, u), np.clip(-up, 0, 1) * 0.6)
        return mix(img, fill(light, u), np.clip((up - 0.5) * 3, 0, 1) * np.clip(1 - np.abs(v - 0.55) * 3.5, 0, 1) * 0.8)

    return painter


def staff(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """The gold shaft with darker bands, as the PS1 staff's ornate shaft reads."""
    img = shaded(GOLD, GOLD_LIGHT, GOLD_DARK)(u, v)
    ring = np.mod(v * 9, 1)
    img = mix(img, fill(GOLD_LIGHT, u), band(ring, 0.22, 0.14, 0.08) * 0.42)
    return mix(img, fill(GOLD_DARK, u), band(ring, 0.095, 0.16, 0.06) * 0.62)


def orb(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    axis = 2 * v - 1
    section = np.sqrt(np.clip(1 - axis**2, 0, 1))
    height, forward = np.sin(angle(u)) * section, -np.cos(angle(u)) * section
    light = 0.87 * height + 0.35 * axis + 0.34 * forward
    img = mix(fill(ORB_DARK, u), fill(ORB, u), np.clip(0.6 + light * 0.85, 0, 1))
    img = mix(img, fill(ORB_LIGHT, u), np.clip((light - 0.83) * 6, 0, 1) ** 2)
    return mix(img, fill("#eef8ff", u), np.clip((light - 0.967) * 50, 0, 1))


def pendant(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    return mix(shaded(GOLD, GOLD_LIGHT, GOLD_DARK)(u, v), fill(ORB, u), np.clip((v - 0.8) * 20, 0, 1) * 0.7)


def boot(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Cream boot with a brown turned-down cuff at the knee."""
    img = shaded(BOOT, "#ffffff", BOOT_SHADE, 0.5)(u, v)
    return mix(img, fill(CUFF, u), np.clip((0.22 - v) * 40, 0, 1))


def tuft(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """The fluffy green tuft, paler toward its tip, with fine fibres."""
    img = mix(fill(TUFT, u), fill(TUFT_LIGHT, u), np.clip((v - 0.4) * 1.6, 0, 1))
    return mix(img, fill("#3a8a24", u), np.clip(0.4 - strands(u, v, 9), 0, 1) * 1.2)


def carpet(u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """The carpet slab. On top (up > 0): the white field with yellow left and right triangles between its diagonals,
    thin green lines along the diagonals, a thin purple line and the thick red border; a fine weave over all. The
    underside is darker red. v runs from the front edge (0) to the back (1)."""
    a = angle(u)
    up, c = np.sin(a), np.cos(a)
    x = np.sign(c) * np.abs(c) ** (2 / CARPET_POWER)
    y = (v - 0.5) * 2
    # Distance in from the edge, in border widths, with the carpet about as long as it is wide.
    edge = np.minimum(1 - np.abs(x), (1 - np.abs(y)) * 1.2)
    side = np.abs(x) > np.abs(y)
    field = np.where(
        side[..., None],
        mix(fill(SIDE, u), fill(SIDE_SHADE, u), np.clip(np.abs(x) - 0.5, 0, 1) * 0.6),
        mix(fill(FIELD, u), fill(FIELD_SHADE, u), np.clip(np.abs(y) - 0.5, 0, 1) * 0.6),
    )
    img = mix(field, fill(LINE, u), band(np.abs(x) - np.abs(y), 0, 0.03, 0.01) * (edge > 0.12))
    img = mix(img, fill(PURPLE, u), band(edge, 0.1, 0.018, 0.006))
    img = mix(img, mix(fill(BORDER, u), fill(BORDER_DARK, u), np.clip((0.04 - edge) * 12, 0, 1)), np.clip((0.08 - edge) * 80, 0, 1))
    weave = (np.sin(2 * np.pi * x * 160) * np.sin(2 * np.pi * v * 160) > 0.5) * 0.07
    img = mix(img, fill("#000000", u), np.broadcast_to(weave, u.shape))
    top = np.clip(up * 6, 0, 1)
    return mix(mix(fill(UNDER, u), fill(BORDER_DARK, u), np.clip((0.1 - edge) * 10, 0, 1)), img, top)


PAINTERS: dict[str, Painter] = {
    "hair": hair,
    "lock": lock,
    "skin": skin,
    "hand": shaded(SKIN, "#fff0e8", SKIN_SHADE, 0.4),
    "eye": eye,
    "mouth": mouth,
    "robe": robe,
    "sleeve": sleeve,
    "cowl": cowl,
    "pendant": pendant,
    "boot": boot,
    "shoe": shaded(SHOE, SHOE_LIGHT, TRIM_DARK),
    "staff": staff,
    "gold": shaded(GOLD, GOLD_LIGHT, GOLD_DARK),
    "orb": orb,
    "tie": ball(ORB, ORB_LIGHT, ORB_DARK),
    "tuft": tuft,
    "carpet": carpet,
}

SIZES: dict[str, tuple[int, int]] = {
    "carpet": (512, 512),
    "hair": (512, 256),
    "skin": (256, 256),
    "robe": (256, 256),
    "sleeve": (256, 128),
    "lock": (128, 128),
    "eye": (128, 128),
    "cowl": (128, 64),
    "boot": (64, 64),
    "hand": (32, 32),
    "shoe": (64, 64),
    "staff": (64, 64),
    "gold": (64, 64),
    "orb": (64, 64),
    "tie": (64, 64),
    "tuft": (64, 64),
    "mouth": (32, 32),
    "pendant": (32, 32),
}

BACKGROUND = tuple(float(c) for c in hex_rgb(WHITE))
