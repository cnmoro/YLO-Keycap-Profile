"""Verify the printable meshes and all eight editable projects without a slicer."""

import json
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import trimesh as tm

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from breakaway import PRINT, REAR_DOWN
from generate import DIST, UNITS, label, mounts
from print_set import MODEL, MODEL_CONFIG, SAMPLE, SETTINGS


def area_at(mesh, height):
    cut = mesh.section([0, 0, 1], [0, 0, height])
    return cut.to_2D()[0].area


class Breakaway(unittest.TestCase):
    def test_upright_meshes(self):
        for u in UNITS:
            with self.subTest(width=u):
                cap = tm.load(DIST / f"{label(u)}.stl").apply_transform(REAR_DOWN)
                part = tm.load(PRINT / f"{label(u)}-90.stl")
                self.assertTrue(part.is_volume)
                self.assertEqual(part.body_count, 1)
                half = (19.05 * u - 1.05) / 2
                np.testing.assert_allclose(
                    part.bounds,
                    [[-half - 5, -4.70, 0], [half + 5, 10.50, 18]],
                    atol=1e-5,
                )

                # A vertical cut through the necks also crosses both frame sides.
                section = part.section([0, 1, 0], [0, 3.78, 0])
                count = dict(zip(UNITS, [3, 4, 4, 5, 5, 6, 7, 15], strict=True))[u]
                centers = np.linspace(4 - half, half - 4, count)
                self.assertLessEqual(np.diff(centers).max(), 8)
                self.assertEqual(len(section.discrete), count + 2)
                cuts = sorted(section.discrete, key=lambda p: p[:, 0].min())
                for path, center in zip(cuts[1:-1], centers, strict=True):
                    lo, hi = path.min(axis=0), path.max(axis=0)
                    np.testing.assert_allclose(
                        [lo[0], hi[0]], [center - 0.43, center + 0.43], atol=1e-5
                    )
                    np.testing.assert_allclose([lo[2], hi[2]], [0, 0.2], atol=1e-6)

                # All additions are confined to the first layer.
                outside = part.vertices[:, 1] > 3.531
                self.assertLessEqual(part.vertices[outside, 2].max(), 0.200001)
                for mesh in (part, cap):
                    self.assertTrue(mesh.is_watertight)
                for height in (0.28, 9, 17.5):
                    self.assertAlmostEqual(
                        area_at(part, height), area_at(cap, height), places=3
                    )

    def test_individual_projects(self):
        with ZipFile(SAMPLE) as z:
            reference = json.loads(z.read(SETTINGS))
        for u in UNITS:
            with (
                self.subTest(width=u),
                ZipFile(PRINT / f"{label(u)}-A1-mini-PLA.3mf") as z,
            ):
                self.assertIsNone(z.testzip())
                self.assertFalse(any(p.endswith(".gcode") for p in z.namelist()))
                config = json.loads(z.read(SETTINGS))
                self.assertEqual(config, reference)
                self.assertEqual(config["brim_type"], "no_brim")
                self.assertEqual(config["wall_sequence"], "outer wall/inner wall")
                self.assertIn(
                    "wall_sequence", config["different_settings_to_system"][0].split(";")
                )
                self.assertEqual(
                    config["filament_settings_id"], ["Generic PLA @BBL A1M"]
                )
                model = ET.fromstring(z.read(MODEL))
                (item,) = model.findall(".//{*}item")
                transform = list(map(float, item.get("transform").split()))
                self.assertEqual(transform[:9], [-1, 0, 0, 0, 0, -1, 0, -1, 0])
                self.assertAlmostEqual(transform[11], 9)
                metadata = ET.fromstring(z.read(MODEL_CONFIG))
                for override in metadata.iterfind(".//metadata[@key='wall_sequence']"):
                    self.assertEqual(override.get("value"), "outer wall/inner wall")
                (obj,) = metadata.findall("object")
                self.assertEqual(
                    obj.find("metadata[@key='name']").get("value"), label(u)
                )
                self.assertCountEqual(
                    [p.get("subtype") for p in obj.findall("part")],
                    ["normal_part"] + ["support_blocker"] * len(mounts(u)),
                )
                part = obj.find("part[@subtype='normal_part']")
                mesh = tm.load(PRINT / f"{label(u)}-90.stl")
                self.assertEqual(
                    int(part.find("mesh_stat").get("face_count")), len(mesh.faces)
                )
