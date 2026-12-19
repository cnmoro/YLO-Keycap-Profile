"""One-layer U-shaped frame for rear-edge-down YLO prints. All dimensions in mm."""

from math import ceil

import trimesh as tm
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

from generate import DIST, PITCH, ROOT, UNITS, label

PRINT = ROOT / "print"
HALF_HEIGHT = 3.53034
LAYER = 0.20
NECK = 0.86
# In upright coordinates, +Y faces the sockets, Z is the printer's build axis.
REAR_DOWN = [
    [-1, 0, 0, 0],
    [0, 0, -1, HALF_HEIGHT],
    [0, -1, 0, 9],
    [0, 0, 0, 1],
]


def tab_positions(u):
    # Keep each outside tab 4 mm in from its end, even on the spacebar.
    d = 5 + (u - 1) * PITCH / 2
    # Preserve the tested 1U. On longer keys use at least four tabs,
    # spaced evenly with at most 8 mm between neighboring centers.
    intervals = 2 if u == 1 else max(3, ceil(2 * d / 8))
    return tuple(d * (2 * i - intervals) / intervals for i in range(intervals + 1))


def tab(x):
    a = NECK / 2
    return Polygon(
        [
            (x + dx, y)
            for dx, y in [
                (-1.22, 5.95),
                (-1.22, 5.14),
                (-a, 4.10),
                (-a, 2.95),
                (a, 2.95),
                (a, 4.10),
                (1.22, 5.14),
                (1.22, 5.95),
            ]
        ]
    )


def rounded(rect, radius):
    return rect.buffer(-radius, join_style="mitre").buffer(radius, quad_segs=24)


def frame(u):
    half = 9 + (u - 1) * PITCH / 2
    outside = rounded(box(-half - 5, -4.70, half + 5, 10.50), 2.20)
    inside = rounded(box(-half - 0.20, -10, half + 0.20, 5.30), 1.15)
    outline = unary_union([outside.difference(inside), *map(tab, tab_positions(u))])
    return tm.creation.extrude_polygon(outline, LAYER, engine="earcut")


def upright(u):
    cap = tm.load(DIST / f"{label(u)}.stl").apply_transform(REAR_DOWN)
    solid = tm.boolean.union([cap, frame(u)], engine="manifold")
    if not solid.is_volume or solid.body_count != 1:
        raise ValueError(f"{label(u)} has a detached or invalid frame")
    return solid


def export_stls():
    PRINT.mkdir(exist_ok=True)
    for u in UNITS:
        path = PRINT / f"{label(u)}-90.stl"
        upright(u).export(path)
        print(path, flush=True)


if __name__ == "__main__":
    export_stls()
