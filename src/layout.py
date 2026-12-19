"""US ANSI 60%, five rows, 61 keys. Positions point to switch centres, in mm."""

import math
from collections import Counter
from itertools import combinations

from generate import PITCH, UNITS

ROWS = [
    [1] * 13 + [2],
    [1.5] + [1] * 12 + [1.5],
    [1.75] + [1] * 11 + [2.25],
    [2.25] + [1] * 10 + [2.75],
    [1.25] * 3 + [6.25] + [1.25] * 4,
]


def layout():
    result = []
    for i, row in enumerate(ROWS):
        assert sum(row) == 15
        x = -7.5
        for u in row:
            result.append([u, (x + u / 2) * PITCH, (2 - i) * PITCH])
            x += u
    assert len(result) == 61
    return result


def audit_layout(measured):
    grid = layout()
    closest = math.inf
    # Sweeping each cap along Z leaves its XY bounding box unchanged.
    for (u, x, y), (v, X, Y) in combinations(grid, 2):
        dx = max(0, abs(x - X) - (measured[u][0] + measured[v][0]) / 2)
        dy = max(0, abs(y - Y) - (measured[u][1] + measured[v][1]) / 2)
        closest = min(closest, math.hypot(dx, dy))
    assert closest > 1.049
    return round(closest, 4)


COUNTS = Counter(k[0] for k in layout())
assert set(COUNTS) == set(UNITS)
