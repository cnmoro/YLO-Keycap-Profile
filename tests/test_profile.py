"""Fast checks on the committed STLs, independent of Blender, OCP, and the slicer."""

import csv
import hashlib
import json
import sys
import unittest
from pathlib import Path

import numpy as np
import trimesh as tm
from shapely.geometry import Polygon

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from generate import DIST, ROOT, UNITS, label, mounts
from layout import COUNTS, audit_layout


class Family(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.meshes = {u: tm.load(DIST / (label(u) + ".stl")) for u in UNITS}
        cls.results = json.loads((ROOT / "docs/verification.json").read_text())

    def test_layout(self):
        self.assertEqual([COUNTS[u] for u in UNITS], [46, 7, 2, 1, 1, 2, 1, 1])
        self.assertEqual(
            audit_layout({u: m.extents for u, m in self.meshes.items()}), 1.05
        )

    def test_manifold_dimensions(self):
        for u, m in self.meshes.items():
            with self.subTest(u=u):
                self.assertTrue(m.is_volume and m.is_winding_consistent)
                self.assertEqual(m.euler_number, 2)
                self.assertEqual(m.body_count, 1)
                self.assertAlmostEqual(m.bounds[0, 2], 0.0)
                np.testing.assert_allclose(
                    m.extents, [19.05 * u - 1.05, 18, 7.061], atol=0.001
                )

    def test_sockets_and_uninterrupted_roof(self):
        for u, m in self.meshes.items():
            for z in (1.13, 3.67, 4.28, 4.39, 4.43):
                with self.subTest(u=u, z=z):
                    sec = m.section([0, 0, 1], [0, 0, z])
                    paths = sorted(
                        [Polygon(v[:, :2]) for v in sec.discrete], key=lambda q: -q.area
                    )
                    if z > 4.4:
                        self.assertEqual(len(paths), 1)
                        continue
                    n = len(mounts(u))
                    self.assertEqual(len(paths), 2 + n * (1 + (z < 4)))
                    # A full circle around each boss at every height excludes radial struts.
                    for x, p in zip(
                        sorted(mounts(u)),
                        sorted(paths[2 : 2 + n], key=lambda q: q.centroid.x),
                    ):
                        r = np.linalg.norm(
                            np.asarray(p.exterior.coords) - [x, 0], axis=1
                        )
                        self.assertLess(np.ptp(r), 0.003)
                        self.assertLess(abs(p.centroid.x - x), 0.002)
                        if z < 3.84:
                            self.assertAlmostEqual(float(max(r)), 2.75, places=3)
                    if z < 4:
                        for q in paths[2 + n :]:
                            self.assertTrue(8.0 < q.area < 10.5)
                            self.assertAlmostEqual(
                                q.bounds[2] - q.bounds[0], 4.22, places=3
                            )
                            self.assertAlmostEqual(
                                q.bounds[3] - q.bounds[1], 4.2, places=3
                            )

    def test_seat(self):
        x, y, z = self.meshes[1].vertices.T
        s = (np.hypot(x, y) < 6.15) & (z > 5)
        self.assertGreater(s.sum(), 5000)
        np.testing.assert_allclose(
            z[s],
            5.62 + x[s] ** 2 / 52 + y[s] ** 2 / 64 + 0.00045 * y[s] ** 3,
            atol=0.00001,
        )

    def test_motion_artifacts(self):
        with (ROOT / "docs/motion.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 1080)
        self.assertEqual(len(self.results["keys"]), 8)
        for row in self.results["keys"]:
            f = DIST / (row["name"] + ".stl")
            self.assertEqual(hashlib.sha256(f.read_bytes()).hexdigest(), row["sha256"])
            part = [p for p in rows if p["part"] == row["name"]]
            self.assertEqual(len(part), 135)
            self.assertGreater(row["insertion_mm"], 0.02)
            self.assertGreater(row["mx_body_mm"], 0.4)
            for p in part:
                self.assertTrue(all(float(x) > 0 for x in list(p.values())[3:] if x))
            if row["u"] >= 2:
                self.assertGreater(row["stab_body_mm"], 0.45)
                self.assertGreater(row["wire_mm"], 0.2)


if __name__ == "__main__":
    unittest.main()
