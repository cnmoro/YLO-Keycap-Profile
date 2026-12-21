"""Verify the editable ANSI set without needing a local slicer installation."""

import json
import sys
import unittest
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from generate import UNITS, label, mounts
from layout import COUNTS
from print_set import MODEL, MODEL_CONFIG, ORIGINS, OUTPUT, SAMPLE, SETTINGS


def metadata(node):
    return {m.get("key"): m.get("value") for m in node.findall("metadata")}


class FullSet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with ZipFile(OUTPUT) as z:
            cls.model = ET.fromstring(z.read(MODEL))
            cls.config = ET.fromstring(z.read(MODEL_CONFIG))
            cls.settings = json.loads(z.read(SETTINGS))

    def test_profile_and_packaging(self):
        with ZipFile(OUTPUT) as z, ZipFile(SAMPLE) as sample:
            self.assertIsNone(z.testzip())
            self.assertFalse(any(n.endswith(".gcode") for n in z.namelist()))
            reference = json.loads(sample.read(SETTINGS))
            for key in (
                "printer_settings_id",
                "filament_settings_id",
                "curr_bed_type",
                "different_settings_to_system",
                *reference["different_settings_to_system"][0].split(";"),
            ):
                self.assertEqual(self.settings[key], reference[key], key)
        self.assertEqual(self.settings["print_sequence"], "by layer")
        self.assertEqual(self.settings["wall_sequence"], "outer wall/inner wall")
        self.assertIn(
            "wall_sequence", self.settings["different_settings_to_system"][0].split(";")
        )
        for override in self.config.iterfind(".//metadata[@key='wall_sequence']"):
            self.assertEqual(override.get("value"), "outer wall/inner wall")

    def test_instances_and_socket_blockers(self):
        units = {label(u): u for u in UNITS}
        objects = {o.get("id"): o for o in self.config.findall("object")}
        widths = {k: units[metadata(o)["name"]] for k, o in objects.items()}
        blocked = {}
        for obj in self.model.findall("./{*}resources/{*}object"):
            k = obj.get("id")
            parts = {p.get("id"): p.get("subtype") for p in objects[k].findall("part")}
            centers = []
            for comp in obj.findall("./{*}components/{*}component"):
                if parts[comp.get("objectid")] == "support_blocker":
                    pos = list(map(float, comp.get("transform").split()))[-3:]
                    self.assertAlmostEqual(pos[1], -3.05, places=4)
                    self.assertAlmostEqual(pos[2], 1.10, places=4)
                    centers.append(round(pos[0], 3))
            self.assertCountEqual(centers, mounts(widths[k]))
            blocked[k] = len(centers)
        by_object = defaultdict(list)
        for item in self.model.findall("./{*}build/{*}item"):
            self.assertEqual(item.get("printable"), "1")
            by_object[item.get("objectid")].append(
                list(map(float, item.get("transform").split()))
            )
        locations = {
            (k, i): pos for k, items in by_object.items() for i, pos in enumerate(items)
        }
        self.assertEqual(Counter(widths[k] for k, i in locations), COUNTS)
        self.assertEqual(sum(blocked[k] for k, i in locations), 71)
        plates = self.config.findall("plate")
        self.assertEqual(
            [len(p.findall("model_instance")) for p in plates], [23, 23, 15]
        )
        used = set()
        for plate, (ox, oy) in zip(plates, ORIGINS, strict=True):
            object_ids = {
                metadata(p)["object_id"] for p in plate.findall("model_instance")
            }
            self.assertTrue(used.isdisjoint(object_ids))
            used.update(object_ids)
            boxes = []
            for item in plate.findall("model_instance"):
                data = metadata(item)
                k = data["object_id"]
                pose = locations.pop((k, int(data["instance_id"])))
                self.assertEqual(pose[:9], [-1, 0, 0, 0, 0, -1, 0, -1, 0])
                self.assertAlmostEqual(pose[11], 9)
                # Center the U-frame on its true footprint, offset from the key.
                x, y = pose[9] - ox, pose[10] - oy
                half = (19.05 * widths[k] - 1.05) / 2 + 5
                y -= 3.53034
                box = (x - half, y - 4.7, x + half, y + 10.5)
                self.assertGreaterEqual(
                    min(box[0], box[1], 180 - box[2], 180 - box[3]), 8
                )
                boxes.append(box)
            for a, b in combinations(boxes, 2):
                self.assertGreaterEqual(
                    max(a[0] - b[2], b[0] - a[2], a[1] - b[3], b[1] - a[3]), 10.49
                )
        self.assertFalse(locations)
