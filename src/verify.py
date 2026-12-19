"""Rigid interference tests on the released STL meshes and KiSwitch solids, millimetres."""

import csv
import hashlib
import json

import fcl
import numpy as np
import trimesh as tm

from generate import DIST, ROOT, UNITS, label, mounts
from hardware import SEAT, STROKE, hardware, wire_pivot, wire_transform
from layout import COUNTS, audit_layout


def obj(mesh):
    b = fcl.BVHModel()
    b.beginModel(len(mesh.faces), len(mesh.vertices))
    b.addSubModel(mesh.vertices, mesh.faces)
    b.endModel()
    return fcl.CollisionObject(b)


def gap(a, b):
    v = fcl.distance(a, b, fcl.DistanceRequest(), fcl.DistanceResult())
    if v <= 0:
        raise ValueError(f"Contact outside the seat: {v}")
    return v


def above(m, z):
    # Whole triangles, conservatively keep any triangle reaching above the bound.
    return m.submesh([m.triangles[:, :, 2].max(axis=1) > z], append=True, repair=False)


def cross(m):
    # The plane at 11.75 is meant to carry force. Keep just the male projection above it.
    return above(m, SEAT + 0.0001)


def run():
    records = []
    sizes = {}
    metrics = []
    cad = {k: hardware(k) for k in (0, 2, 3)}
    mx = cad[0]
    fixed = tm.util.concatenate([above(mx[j], 7.0) for j in [0, 1, 4]])
    bodies = [
        obj(fixed),
        obj(fixed.copy().apply_transform(np.diag([-1.0, -1.0, 1.0, 1.0]))),
    ]
    # Part 6 is the floating click jacket, inside the travelling stem, not a fixed housing.
    # It cannot stay at rest once the plunger flange contacts it after 1.50 mm.
    # Use the latest possible take-up, leaving it as high as the flange allows.
    jacket_top = mx[6].bounds[1, 2]
    flange = (
        mx[2]
        .vertices[
            (np.abs(mx[2].vertices[:, 0]) > 3.5) & (mx[2].vertices[:, 2] > 7.0), 2
        ]
        .min()
    )
    assert np.isclose(flange, 9.55) and np.isclose(jacket_top, 8.05)
    pin = obj(cross(mx[2]))
    # Stop depth from CAD shoulders. The 4 mm stroke is the nominal MX Red spec.
    assert np.isclose(mx[2].bounds[1, 2] - SEAT, 3.70)
    stabs = {}
    for k in (2, 3):
        st = cad[k]
        stabs[k] = (
            [obj(cross(st[j])) for j in [1, 3]],
            obj(tm.util.concatenate([st[2], st[4]])),
            obj(st[0]),
            wire_pivot(st[0]),
        )
    for u in UNITS:
        name = label(u)
        path = DIST / (name + ".stl")
        m = tm.load(path)
        assert m.is_volume and m.body_count == 1 and m.euler_number == 2
        assert np.isclose(m.bounds[0, 2], 0) and np.allclose(
            m.extents, [u * 19.05 - 1.05, 18, 7.061], atol=0.001
        )
        sizes[u] = m.extents
        cap = obj(m)
        has = u >= 2
        if has:
            sides, block, wire, pair = stabs[3 if u == 6.25 else 2]
        # Straight insertion in 0.04 mm increments. Distance is 1-Lipschitz under translation,
        # so a sampled minimum >0.020 mm excludes an unseen crossing between samples.
        insert = []
        stab = []
        for h in np.linspace(3.72, 0, 94):
            cap.setTranslation(np.array([0, 0, SEAT + h]))
            insert.append(gap(cap, pin))
            if has:
                stab.append(min(gap(cap, b) for b in sides))
            records.append(
                [
                    name,
                    "insert",
                    round(h, 4),
                    round(insert[-1], 6),
                    round(stab[-1], 6) if has else "",
                    "",
                    "",
                    "",
                    "",
                ]
            )
        assert min(insert + stab) > 0.020, (name, min(insert + stab))
        # The key and the sliders translate together after insertion, so their fit is invariant.
        body = []
        case = []
        link = []
        for down in np.linspace(0, STROKE, 41):
            cap.setTranslation(np.array([0.0, 0.0, SEAT - down]))
            assert SEAT - down - min(jacket_top, flange - down) > 2.19
            body.append([gap(cap, b) for b in bodies])
            if has:
                case.append(gap(cap, block))
                tr = wire_transform(*pair, down)
                wire.setTransform(fcl.Transform(tr[:3, :3], tr[:3, 3]))
                link.append(gap(cap, wire))
            records.append(
                [
                    name,
                    "press",
                    round(down, 4),
                    round(insert[-1], 6),
                    round(stab[-1], 6) if has else "",
                    *np.round(body[-1], 6),
                    round(case[-1], 6) if has else "",
                    round(link[-1], 6) if has else "",
                ]
            )
        assert np.min(body) > 0.05
        if has:
            # At most 0.05 mm to the closest sample plus wire rotation margin.
            assert min(case) > 0.05 and min(link) > 0.2
        row = {
            "name": name,
            "u": u,
            "count": COUNTS[u],
            "size_mm": m.extents.round(4).tolist(),
            "mount_x_mm": mounts(u),
            "volume_mm3": round(m.volume, 2),
            "faces": len(m.faces),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "insertion_mm": round(min(insert), 6),
            "stab_insertion_mm": round(min(stab), 6) if has else None,
            "mx_body_mm": round(float(np.min(body)), 6),
            "stab_body_mm": round(min(case), 6) if has else None,
            "wire_mm": round(min(link), 6) if has else None,
        }
        print(row, flush=True)
        metrics.append(row)
    result = {
        "assembly_positions": 94,
        "travel_positions": 41,
        "travel_mm": STROKE,
        "adjacent_mm": audit_layout(sizes),
        "keys": metrics,
    }
    docs = ROOT / "docs"
    with (docs / "motion.csv").open("w", newline="", encoding="utf8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "part",
                "phase",
                "lift_or_travel_mm",
                "mx_cross_mm",
                "stab_cross_mm",
                "housing_A_mm",
                "housing_B_mm",
                "stab_housing_mm",
                "wire_mm",
            ]
        )
        writer.writerows(records)
    (docs / "verification.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf8"
    )
    print(
        "PASS",
        len(records),
        "samples",
        result["adjacent_mm"],
        "mm inter-key gap",
        flush=True,
    )


if __name__ == "__main__":
    run()
