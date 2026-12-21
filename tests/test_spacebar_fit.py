"""Guard the dimensions, provenance and sampled motion of both spacebar probes."""

import csv
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


class SpacebarFit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pcb = json.loads((DOCS / "spacebar-fit.json").read_text())
        cls.plate = json.loads((DOCS / "spacebar-plate.json").read_text())

    def test_references_and_travel(self):
        bar = ROOT / "stl" / "YLO-6.25U.stl"
        for report in (self.pcb, self.plate):
            self.assertEqual(report["bar"], bar.name)
            self.assertEqual(
                report["sha256"], hashlib.sha256(bar.read_bytes()).hexdigest()
            )
            self.assertEqual(
                [p["down_mm"] for p in report["poses"]], [i / 10 for i in range(41)]
            )
            for pose in report["poses"]:
                self.assertGreater(pose["cap_housing_mm"], 0.39)
                self.assertGreater(pose["cap_wire_mm"], 2.9)
            lift = report["housing_lift_vs_bottom_gap_mm"]
            self.assertEqual(lift["0.00"], report["poses"][-1]["cap_housing_mm"])
            self.assertGreater(lift["0.49"], 0)
            self.assertEqual(lift["0.50"], 0)

    def test_kiswitch_matches_motion_csv(self):
        ref = ROOT / "references" / self.pcb["reference"]
        self.assertEqual(
            self.pcb["reference_sha256"], hashlib.sha256(ref.read_bytes()).hexdigest()
        )
        with (DOCS / "motion.csv").open(newline="") as file:
            rows = [
                row
                for row in csv.DictReader(file)
                if row["part"] == "YLO-6.25U" and row["phase"] == "press"
            ]
        for row, pose in zip(rows, self.pcb["poses"], strict=True):
            self.assertEqual(float(row["lift_or_travel_mm"]), pose["down_mm"])
            self.assertAlmostEqual(
                float(row["stab_housing_mm"]), pose["cap_housing_mm"], places=5
            )
            self.assertAlmostEqual(float(row["wire_mm"]), pose["cap_wire_mm"], places=5)
            self.assertEqual(pose["slider_guide_mm"] == 0, pose["down_mm"] == 0)
        self.assertEqual(self.pcb["slider_contact_x_at_bottom_mm"], [0.4, 0.2])

    def test_plate_guides_and_offsets(self):
        self.assertEqual(
            self.plate["reference_sha256"],
            "bea27e9e4e7feef47b828bc2696facda86fa1efda8c482995e31c6d7cadb2caa",
        )
        self.assertIsNone(self.plate["slider_contact_x_at_bottom_mm"])
        self.assertTrue(all(p["slider_guide_mm"] is None for p in self.plate["poses"]))
        self.assertAlmostEqual(
            self.plate["poses"][36]["cap_housing_mm"], 0.478, places=3
        )
        for report, x, y in ((self.pcb, 0.069, 0.026), (self.plate, 0.062, 0.076)):
            for axis, expected in (("x", x), ("y", y)):
                negative, positive = report["pin_contact_offsets_mm"][axis]
                for value in (negative, positive):
                    self.assertAlmostEqual(value, expected, places=3)
