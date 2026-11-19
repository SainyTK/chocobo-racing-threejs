from __future__ import annotations

from mathutils import Vector

from pipeline.geometry import Part, box, lathe


def boards(name: str, start: Vector, end: Vector, wall: float, floor: float, rim: float) -> list[Part]:
    parts = []
    axis = end - start
    height = (rim - floor) / 3
    for row in range(3):
        offset = Vector((0, 0, floor + (row + 0.5) * height))
        board = box(f"{name}_{row}", "planks", start + offset, end + offset, wall / 2, (height - 0.004) / 2, power=8, around=12)
        uv = [((p - start).dot(axis) / axis.length_squared, (p.z - floor) / (rim - floor)) for p in board.verts]
        board.uvs = [[uv[i] for i in face] for face in board.faces]
        parts.append(board)
    return parts


def corner_post(x: float, y: float, half_width: float, floor: float, rim: float) -> list[Part]:
    name = "front" if y < 0 else "back"
    parts = []
    for label, low, high, width in (("iron", floor - 0.04, rim + 0.02, half_width), ("cap", rim - 0.048, rim + 0.035, half_width + 0.014)):
        parts.append(box(f"{name}_{label}", "post", (x, y, low), (x, y, high), width, width, power=8, up_hint=(0, -1, 0)))
    for i, direction in enumerate((Vector((1, 0, 0)), Vector((0, 1 if y > 0 else -1, 0)))):
        for row in range(3):
            z = floor + (rim - floor) * (row + 0.5) / 3
            base = Vector((x, y, z)) + direction * half_width
            rivet = lathe(f"{name}_rivet_{i}_{row}", "rivet", base, direction, [(-0.003, 0.036), (0.015, 0.028), (0.022, 0)], 8)
            rivet.outline = False
            parts.append(rivet)
    return parts
