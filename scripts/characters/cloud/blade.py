from __future__ import annotations

from mathutils import Vector

from pipeline.geometry import Part


def blade(guard: Vector, direction: Vector, length: float) -> Part:
    across = direction.cross(Vector((0.55, 1, 0.12))).normalized()
    normal = across.cross(direction).normalized()
    section = [(-1, 0), (-0.65, 0.047), (0.88, 0.047), (1, 0.029), (1, -0.029), (0.88, -0.047), (-0.65, -0.047)]
    stations = [(0.038, 0.19), (0.085, 0.215), (length - 0.29, 0.215), (length, 0.215)]
    verts, uv, faces = [], [], []
    for index, (height, half_width) in enumerate(stations):
        for x, relief in section:
            h = height - ((x + 1) * 0.134 if index == len(stations) - 1 else 0)
            verts.append(guard + direction * h + across * x * half_width + normal * relief)
            uv.append(((x + 1) / 2, h / length))
    count = len(section)
    for j in range(len(stations) - 1):
        for i in range(count):
            a, b = j * count + i, j * count + (i + 1) % count
            faces.append((a, b, b + count, a + count))
    faces.extend([tuple(reversed(range(count))), tuple(range(len(verts) - count, len(verts)))])
    return Part("sword_flat", "blade", verts, faces, [[uv[i] for i in f] for f in faces], params=uv)
