"""YLO • ANSI 60% | dimensions in mm, +Z up, -Y toward the typist."""

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import trimesh as tm
from scipy.interpolate import CubicSpline

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
DIST = ROOT / "stl"
UNITS = (1, 1.25, 1.5, 1.75, 2, 2.25, 2.75, 6.25)
PITCH = 19.05
PROFILE = [
    (2.715, 0),
    (2.75, 0.13),
    (2.75, 3.84),
    (2.755, 3.92),
    (2.773, 4.00),
    (2.804, 4.08),
    (2.849, 4.146),
    (2.877, 4.172),
    (3.260, 4.380),
    (3.35, 4.396),
    (3.416, 4.4),
    (3.416, 4.60),
]


def label(u):
    return f"YLO-{u:g}U"


def mounts(u):
    dx = 50 if u == 6.25 else 11.9
    return [0, -dx, dx] if u >= 2 else [0]


def shell(u):
    extra = (u - 1) * PITCH / 2
    N = 288 if u < 3 else 560
    a = np.arange(N) * (2 * np.pi / N)
    X, Y = np.sin(a), np.cos(a)
    X[abs(X) < 1.0e-12] = 0.0
    Y[abs(Y) < 1.0e-12] = 0.0
    phi = np.degrees(np.arccos(np.clip(Y, -1, 1)))
    rings = []

    def ring(r, z):
        x = X * r
        # The extension saturates before the corners. Do not stretch the mount or the corner radii.
        s = np.clip(x / 5.25, -1.0, 1.0)
        x = x + extra * (1.875 * s - 1.25 * s**3 + 0.375 * s**5)
        rings.append(np.column_stack((x, Y * r, z + np.zeros(N))))

    def rsq(h, R):
        # Polar distance to a true filleted square
        c = h - R
        d = np.maximum(abs(X), abs(Y))
        b = c * (abs(X) + abs(Y))
        return np.where(
            h * np.minimum(abs(X), abs(Y)) <= c * d,
            h / d,
            b + np.sqrt(np.maximum(0, b * b - 2 * c * c + R * R)),
        )

    def cubic(p, q, r, s, t):
        u = 1 - t
        return u**3 * p + 3 * u * u * t * q + 3 * u * t * t * r + t**3 * s

    def polar(angles, values):
        return CubicSpline(angles, values, bc_type="clamped")(phi)

    # Horizontal bridging land. Two-stage draft to clear both orientations of a switch housing.
    for h, r, z in [
        (5.76, 1.01, 4.40),
        (7.42, 1.85, 2.60),
        (7.78, 1.93, 1.06),
        (7.78, 1.93, 0.19),
        (7.95, 2.10, 0),
    ]:
        ring(rsq(h, r), z)
    # Small bottom chamfer gives first-layer squeeze somewhere to go.
    for h, r, z in [
        (8.76, 2.36, 0),
        (8.969, 2.569, 0.209),
        (8.993, 2.593, 0.25),
        (9.0, 2.60, 0.30),
        (9.0, 2.60, 1.08),
    ]:
        ring(rsq(h, r), z)
    for t in np.linspace(0, 1, 22)[1:]:
        ring(rsq(9 - 0.225 * t * t, 2.60 + 0.63 * t * t), 1.08 + 2.37 * t)
    wall = rsq(8.775, 3.23)
    # The shoulder line belongs only to the perimeter. A single smooth polynomial
    # defines the seat in XY, so its curvature never follows the triangular outline.
    dist = polar(
        [0, 15, 30, 43, 53, 65, 77, 90, 105, 120, 135, 150, 165, 180],
        [
            6.74,
            6.96,
            7.73,
            8.86,
            9.01,
            8.43,
            7.74,
            7.25,
            7.00,
            6.98,
            7.15,
            7.45,
            7.78,
            7.90,
        ],
    )
    floor = 5.62

    def dish(r):
        x, y = X * r, Y * r
        return floor + x * x / 52.0 + y * y / 64.0 + 0.00045 * y**3

    # At the crown, smoothly turn the surface outwards. The fade has zero
    # curvature and horizontal tangent where it meets the rounded rollover.
    fade = 0.58
    lip = dish(dist - 0.5 * fade)
    slope = (wall - rsq(8.775 + 0.0045, 3.23 - 0.0126)) / 0.0237
    for t in np.linspace(0, 1, 49)[1:]:
        r = cubic(wall, wall + slope * 1.56, dist + 0.46 * (wall - dist), dist, t)
        z = cubic(3.45, 5.01, lip, lip, t)
        ring(r, z)
    for t in np.linspace(1, 0, 12)[1:-1]:
        r = dist - fade + fade * t
        ring(r, dish(dist - fade + fade * (t - t**3 + 0.5 * t**4)))
    for t in np.linspace(1, 0, 50)[:-1]:
        r = (dist - fade) * t
        ring(r, dish(r))

    v = np.vstack(rings + [np.array([[0, 0, 4.40], [0, 0, floor]])])
    faces = []
    ii = np.arange(N)
    jj = (ii + 1) % N

    def triangles(x, y, z):
        faces.append(np.stack(np.broadcast_arrays(x, y, z), axis=1))

    triangles(len(v) - 2, ii, jj)
    for k in range(len(rings) - 1):
        i = ii + k * N
        j = jj + k * N
        # Equally sample each mirror half, and use the shorter diagonal on the swept apron.
        test = np.sum((v[j + N] - v[i]) ** 2, axis=1) <= np.sum(
            (v[i + N] - v[j]) ** 2, axis=1
        )
        u, w = i[test], j[test]
        triangles(u, u + N, w + N)
        triangles(u, w + N, w)
        u, w = i[~test], j[~test]
        triangles(u, u + N, w)
        triangles(w, u + N, w + N)
    triangles(len(v) - 1, jj + (len(rings) - 1) * N, ii + (len(rings) - 1) * N)
    obj = tm.Trimesh(v, np.vstack(faces), process=False)
    assert obj.is_volume and obj.euler_number == 2
    return obj


def cross(width_x, width_y, dx=0, dy=0):
    u, v = width_x / 2, width_y / 2
    L, H = 2.11 + dx, 2.10 + dy
    # radius on the outer tips keeps the socket wall intact in FDM
    r = 0.095
    q = []
    for x, y in [(L - r, v - r), (u - r, H - r)]:
        if q:
            q.append((u, v))
        for ang in np.linspace(0, np.pi / 2, 5):
            q.append((x + r * np.cos(ang), y + r * np.sin(ang)))
    return [
        (round(float(x), 6), round(float(y), 6))
        for x, y in q
        + [(-a, b) for a, b in q[::-1]]
        + [(-a, -b) for a, b in q]
        + [(a, -b) for a, b in q[::-1]]
    ]


def socket(stab):
    # Small lead-in, then a shallow taper. Wider across X for short stabilizer offsets.
    rows = [
        (-0.045, 1.49, 1.62, 0.060, 0.064),
        (0.32, 1.21, 1.39, 0, 0),
        (1.15, 1.19, 1.37, 0, 0),
        (3.80, 1.16, 1.35, 0, 0),
        (4.0, 1.16, 1.35, 0, 0),
    ]
    return [
        (z, cross(x + (0.075 if stab else 0), y, dx, dy)) for z, x, y, dx, dy in rows
    ]


def generate(u):
    name = label(u)
    folder = BUILD / name
    folder.mkdir(exist_ok=True, parents=True)
    DIST.mkdir(exist_ok=True)
    stem = tm.creation.revolve([(0, 0), *PROFILE, (0, 4.60)], sections=128)
    blank = tm.boolean.union(
        [shell(u)] + [stem.copy().apply_translation([x, 0, 0]) for x in mounts(u)],
        engine="manifold",
    )
    assert blank.is_volume and blank.euler_number == 2
    blank.export(folder / "body.stl")
    ops = ['units("mm")', 'ylo = load("body.stl")']
    for x in mounts(u):
        ops.append(f"  | cut(loft({socket(bool(x))}) | move({x},0,0))")
    ops.append(
        '  | mat("YLO", color=(0.065,0.40,0.385), roughness=0.46) | smooth(angle=33)'
    )
    (folder / "model.sculpt").write_text("\n".join(ops) + "\n", encoding="utf-8")
    output = DIST / (name + ".stl")
    result = subprocess.run(
        [
            "codesculpt",
            "eval",
            "--strict",
            "--max-faces",
            "400000",
            "--print",
            "a1/pla",
            "--json",
            "--out",
            str(output),
            "model.sculpt",
        ],
        check=False,
        cwd=folder,
        capture_output=True,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.decode() + result.stdout.decode()[:600])
    data = json.loads(result.stdout)
    (folder / "model.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    m = tm.load(output)
    print(
        name,
        len(m.faces),
        m.extents.round(4),
        round(m.volume, 3),
        m.is_volume,
        m.euler_number,
        data["print"]["line"],
        flush=True,
    )
    assert m.is_volume and m.euler_number == 2 and m.body_count == 1
    assert abs(m.extents[0] - (u * PITCH - 1.05)) < 0.0002 and m.extents[1] == 18.0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("widths", type=float, nargs="*")
    args = parser.parse_args()
    for units in args.widths or UNITS:
        if units not in UNITS:
            parser.error(f"Pick from {UNITS}")
        generate(units)
