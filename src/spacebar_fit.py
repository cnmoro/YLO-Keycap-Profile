"""Rigid clearance probes for a YLO 6.25U and two MX stabilizer references.

Each offset is an independent experiment. No spring, friction, elastic
deformation, wire compliance or probabilistic printer tolerance is implied.
"""

import argparse
import hashlib
import json
import tempfile
from pathlib import Path

import fcl
import numpy as np
import trimesh as tm

from generate import DIST, ROOT
from hardware import (
    FILES,
    SEAT,
    STROKE,
    hardware,
    tessellate,
    wire_pivot,
    wire_transform,
)
from verify import above, obj

DEFAULT_BAR = DIST / "YLO-6.25U.stl"
REPORTS = ROOT / "docs" / "spacebar-fit.json", ROOT / "docs" / "spacebar-plate.json"
PLATE_SHA256 = "bea27e9e4e7feef47b828bc2696facda86fa1efda8c482995e31c6d7cadb2caa"
CONTACT = 1e-6


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def assembly(plate_step):
    """Return [wire, slider, housing, slider, housing] in the STEP frame."""
    if plate_step is None:
        ref = ROOT / "references" / (FILES[3] + ".stp")
        return hardware(3), SEAT, ref
    # Different solid ordering and datum. Only accept the documented assembly.
    if digest(plate_step) != PLATE_SHA256:
        raise ValueError("Expected the koktoh 6.25U plate STEP in references/README.md")
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        tessellate(4, plate_step, directory=tmp)
        parts = [tm.load(tmp / f"cad4_{i}.stl") for i in (4, 0, 1, 2, 3)]
    # The two shoulders are at 6.6 mm, 3.70 mm below the cross tips.
    return parts, 6.6, plate_step


def clearance(part, fixed, xyz):
    part.setTranslation(np.array(xyz, dtype=float))
    d = fcl.distance(part, fixed, fcl.DistanceRequest(), fcl.DistanceResult())
    # Some FCL builds report -1 for intersections. Never use it as penetration depth.
    return round(max(0.0, d), 6)


def limit(part, fixed, start, direction):
    """Bracket first contact on a single axis, within the local mating surfaces."""

    def at(delta):
        return clearance(part, fixed, np.array(start) + np.array(direction) * delta)

    lo, hi = 0.0, 0.50
    if at(lo) <= CONTACT or at(hi) > CONTACT:
        raise ValueError("Expected clearance at center and contact at 0.50 mm")
    for _ in range(14):
        mid = (lo + hi) / 2
        if at(mid) > CONTACT:
            lo = mid
        else:
            hi = mid
    return round((lo + hi) / 2, 4)


def simulate(path, plate_step=None):
    bar = tm.load(path)
    if (
        not bar.is_volume
        or bar.body_count != 1
        or abs(bar.extents[0] - 118.0125) > 0.001
    ):
        raise ValueError("Expected a bare YLO 6.25U in installed orientation")
    cap = obj(bar)
    st, seat, ref = assembly(plate_step)
    housings = obj(tm.util.concatenate([st[2], st[4]]))
    # The plate reference has internal coincident guide faces. Only check the
    # YLO interfaces on that assembly, never infer free play from those faces.
    slides = [] if plate_step else [(obj(st[j]), obj(st[j + 1])) for j in (1, 3)]
    pins = [obj(above(st[j], seat + 0.0001)) for j in (1, 3)]
    wire = obj(st[0])
    pivot = wire_pivot(st[0])
    cap.setTranslation(np.array([0.0, 0.0, seat]))
    # The two pins translate with the cap. Test lateral registration once,
    # with both sliders centered in their guides, independent of key travel.
    pin_limits = {}
    for name, axis in (("x", 0), ("y", 1)):
        pin_limits[name] = [
            min(limit(p, cap, [0, 0, 0], np.eye(3)[axis] * sign) for p in pins)
            for sign in (-1, 1)
        ]

    guide_limits = None
    if slides:
        guide_limits = [
            min(limit(s, h, [0, 0, -STROKE], [sign, 0, 0]) for s, h in slides)
            for sign in (-1, 1)
        ]
    # Independent vertical intrusion of the housings at full travel.
    extra = {}
    for dz in (0, 0.25, 0.49, 0.50, 0.60):
        extra[f"{dz:.2f}"] = clearance(cap, housings, [0, 0, seat - STROKE - dz])

    positions = []
    for down in np.linspace(0, STROKE, 41):
        height = seat - down
        housing = clearance(cap, housings, [0, 0, height])
        tr = wire_transform(*pivot, down)
        wire.setTransform(fcl.Transform(tr[:3, :3], tr[:3, 3]))
        link = clearance(cap, wire, [0, 0, height])
        guide = min((clearance(s, h, [0, 0, -down]) for s, h in slides), default=None)
        # The KiSwitch slider touches its housing at rest by design.
        if min(housing, link) <= CONTACT or (
            down > 0 and guide is not None and guide <= CONTACT
        ):
            raise ValueError(f"Unexpected nominal contact at {down} mm")
        positions.append(
            {
                "down_mm": round(float(down), 2),
                "cap_housing_mm": housing,
                "cap_wire_mm": link,
                "slider_guide_mm": guide,
            }
        )
    return {
        "bar": path.name,
        "sha256": digest(path),
        "reference": ref.name,
        "reference_sha256": digest(ref),
        "seat_mm": seat,
        "description": (
            "Independent rigid probes. Zero means contact. Null means not evaluated. "
            "Offsets are magnitudes in negative then positive direction. "
            "Return retraces the same poses."
        ),
        "pin_contact_offsets_mm": pin_limits,
        "slider_contact_x_at_bottom_mm": guide_limits,
        "housing_lift_vs_bottom_gap_mm": extra,
        "poses": positions,
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--bar", type=Path, default=DEFAULT_BAR)
    ap.add_argument("--plate-step", type=Path, help="Optional koktoh plate assembly")
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    default = REPORTS[int(args.plate_step is not None)]
    target = (args.out or default).resolve()
    if target in REPORTS and (
        args.bar.resolve() != DEFAULT_BAR.resolve() or target != default
    ):
        ap.error("Give a separate --out file for a custom comparison")
    report = simulate(args.bar, args.plate_step)
    target.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print({k: v for k, v in report.items() if k != "poses"})
    print("Bottom", report["poses"][-1])
