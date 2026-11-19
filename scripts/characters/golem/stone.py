from __future__ import annotations

import numpy as np

from pipeline.atlas import Painter, fill, hex_rgb, mix


def surface(angle: np.ndarray, height: np.ndarray, power: float, length: float) -> np.ndarray:
    radius = (1 - np.abs(height) ** power) ** (1 / power)
    x, y = np.cos(angle), np.sin(angle)
    return np.stack((np.sign(x) * np.abs(x) ** (2 / power) * radius, np.sign(y) * np.abs(y) ** (2 / power) * radius, height * length), axis=-1)


def mineral_noise(points: np.ndarray, frequency: float, seed: int) -> np.ndarray:
    grid = np.random.default_rng(seed).uniform(-1, 1, (24, 24, 24))
    p = points * frequency
    cell = np.floor(p).astype(int)
    fraction = p - cell
    blend = fraction**2 * (3 - 2 * fraction)
    result = np.zeros_like(p[..., 0])
    for corner in np.ndindex(2, 2, 2):
        x, y, z = np.moveaxis((cell + corner) % grid.shape, -1, 0)
        result += grid[x, y, z] * np.prod(np.where(corner, blend, 1 - blend), axis=-1)
    return result


def stone(base: str, seed: int, faces: int, length: float, power: float = 3.0) -> Painter:
    rng = np.random.default_rng(seed)
    n = np.arange(faces)
    heights = (n + rng.uniform(0.15, 0.85, faces)) * (2 / faces) - 1
    angles = n * (np.pi * (3 - np.sqrt(5))) + rng.uniform(-0.35, 0.35, faces)
    sites = surface(angles, heights, power, length)
    values = rng.uniform(-1, 1, faces)
    slopes = rng.uniform(-0.12, 0.12, (faces, 3))

    def painter(u: np.ndarray, v: np.ndarray) -> np.ndarray:
        points = surface(2 * np.pi * u - np.pi / 2, 2 * v - 1, power, length)
        mineral = mineral_noise(points, 3.5, seed)
        grit = mineral_noise(points, 13, seed + 1)
        broken = points + mineral[..., None] * np.array([0.028, -0.045, 0.02])
        near = np.full_like(u, np.inf)
        second = near.copy()
        face = np.zeros_like(u, dtype=int)
        for i, site in enumerate(sites):
            d = np.sum((broken - site) ** 2, axis=-1)
            closer = d < near
            second = np.where(closer, near, np.minimum(second, d))
            face = np.where(closer, i, face)
            near = np.minimum(near, d)
        edge = np.sqrt(second) - np.sqrt(near)
        value = values[face]
        plane = np.sum((points - sites[face]) * slopes[face], axis=-1)
        flecks = np.clip((np.abs(grit) - 0.52) * 4, 0, 1) * np.sign(grit)
        k = 0.98 + 0.12 * value + plane + 0.13 * mineral + 0.07 * grit + 0.11 * flecks
        img = np.clip(hex_rgb(base) * k[..., None], 0, 1)
        split = np.clip((0.46 - mineral) * 1.4, 0, 1)
        chip = np.clip(1 - np.abs(edge - 0.038) / 0.032, 0, 1) * np.clip(value + 0.2, 0, 1)
        img = mix(img, fill("#e1d3c7", u), chip * split * 0.3)
        return mix(img, fill("#322a2a", u), np.clip(1 - edge / 0.024, 0, 1) * split * 0.62)

    return painter
