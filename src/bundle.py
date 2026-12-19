"""Bundle a local, offline WebGL viewer from the checked meshes, CSV and pinned Three.js."""

import base64
import csv
import hashlib
import json
import sys
import tarfile
import urllib.request
import zlib

import numpy as np
import trimesh as tm

from generate import BUILD, DIST, ROOT
from hardware import hardware, wire_pivot
from layout import layout


def b64(b):
    return base64.b64encode(b).decode("ascii")


def mesh(m, budget):
    if len(m.faces) > budget:
        m = m.simplify_quadric_decimation(face_count=budget)
    m = tm.graph.smooth_shade(m, angle=np.deg2rad(36), facet_minarea=None)
    assert len(m.vertices) < 65536 and abs(m.vertices).max() < 81.0
    return [
        b64(np.rint(m.vertices * 400).astype("<i2").tobytes()),
        b64(m.faces.astype("<u2").tobytes()),
    ]


def geometry():
    data = {}
    for row in json.loads((ROOT / "docs/verification.json").read_text())["keys"]:
        p = DIST / (row["name"] + ".stl")
        assert hashlib.sha256(p.read_bytes()).hexdigest() == row["sha256"]
        cap = tm.load(p)
        data[row["name"]] = mesh(cap, 14000 if row["u"] < 3 else 23000)
        cut = cap.slice_plane([0, 0.012, 0], [0, 1, 0], cap=True, engine="earcut")
        data[row["name"] + "cut"] = mesh(cut, 9500)
    hardware_info = {}
    for k in [0, 2, 3]:
        parts = hardware(k)
        for j, m in parts.items():
            data[f"{k}/{j}"] = mesh(m, 12000 if k == 0 else 6500)
        if k:
            hardware_info[k] = [v.tolist() for v in wire_pivot(parts[0])]
    return [data, hardware_info]


def bundle():
    BUILD.mkdir(exist_ok=True)
    tgz = BUILD / "three.tgz"
    if not tgz.is_file():
        urllib.request.urlretrieve(
            "https://registry.npmjs.org/three/-/three-0.180.0.tgz", tgz
        )
    assert (
        hashlib.sha256(tgz.read_bytes()).hexdigest()
        == "ad66d724565ee29a2467277fa84daa5ed0211d6b8d446e9ef29f6bae0cd14144"
    )
    with tarfile.open(tgz) as t:
        core, mod, lic = [
            t.extractfile("package/" + f).read().decode("utf-8")
            for f in ["build/three.core.min.js", "build/three.module.min.js", "LICENSE"]
        ]
    cache = BUILD / "viewer.json"
    if not ("--ui-only" in sys.argv and cache.is_file()):
        geo, hw = geometry()
        result = json.loads((ROOT / "docs/verification.json").read_text())
        rows = list(csv.DictReader((ROOT / "docs/motion.csv").open()))
        for key in result["keys"]:
            key["gaps"] = [
                float(r["housing_A_mm"])
                for r in rows
                if r["part"] == key["name"] and r["phase"] == "press"
            ]
        payload = {
            "meshes": geo,
            "keys": result["keys"],
            "hardware": hw,
            "layout": layout(),
            "core": core,
            "module": mod,
        }
        cache.write_text(
            b64(zlib.compress(json.dumps(payload, separators=(",", ":")).encode(), 9))
        )
    page = (ROOT / "src/viewer.html").read_text(encoding="utf8")
    licenses = (
        lic
        + "\n\nKiSwitch, aefcf65038d48d2666ff14530d482be3c350fa6e\n"
        + (ROOT / "references/LICENSE-MIT").read_text(encoding="utf8")
    )
    (ROOT / "docs/YLO.html").write_text(
        page.replace("__CREDITS__", licenses).replace("__PACK__", cache.read_text()),
        encoding="utf8",
    )


if __name__ == "__main__":
    bundle()
