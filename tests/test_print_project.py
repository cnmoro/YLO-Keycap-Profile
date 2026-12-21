"""Catch process settings that survive CLI slicing but vanish on desktop import."""

import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

PROJECT = Path(__file__).resolve().parents[1] / "print" / "YLO-1U-A1-mini-PLA.3mf"


class PrintProject(unittest.TestCase):
    def test_process_overrides(self):
        with ZipFile(PROJECT) as project:
            config = json.loads(project.read("Metadata/project_settings.config"))

        # The first entry lists overrides to the printer's stock process profile.
        overrides = set(config["different_settings_to_system"][0].split(";"))
        expected = {
            "brim_type": "no_brim",
            "brim_width": "0",
            "brim_object_gap": "0",
            "initial_layer_print_height": "0.2",
            "initial_layer_speed": ["15"],
            "layer_height": "0.2",
            "enable_support": "1",
            "support_type": "normal(auto)",
            "support_style": "snug",
            "support_threshold_angle": "25",
            "support_bottom_z_distance": "0.24",
            "support_top_z_distance": "0.16",
            "support_interface_bottom_layers": "2",
            "support_interface_top_layers": "3",
            "wall_generator": "arachne",
            "wall_sequence": "outer wall/inner wall",
            "min_bead_width": "70%",
            "seam_position": "back",
        }
        for name, value in expected.items():
            with self.subTest(setting=name):
                self.assertIn(name, overrides)
                self.assertEqual(config[name], value)

    def test_mx_profile_covers_every_shared_object(self):
        # These are the knots exported by Studio from the printed 6.25U.
        # A missing line can leave just one size on fixed 0.20 mm layers.
        expected = [
            (0, 0.20),
            (0.20, 0.20),
            (0.21, 0.15),
            (0.41, 0.15),
            (0.48, 0.20),
            (17.60, 0.20),
            (17.68, 0.15),
            (18, 0.15),
        ]
        projects = list(PROJECT.parent.glob("YLO-*-A1-mini-PLA.3mf"))
        self.assertEqual(len(projects), 9)
        for path in projects:
            with self.subTest(project=path.name), ZipFile(path) as z:
                model = ET.fromstring(z.read("Metadata/model_settings.config"))
                curves = (
                    z.read("Metadata/layer_heights_profile.txt").decode().splitlines()
                )
                self.assertEqual(len(curves), len(model.findall("object")))
                for index, row in enumerate(curves, 1):
                    key, raw = row.split("|")
                    self.assertEqual(key, f"object_id={index}")
                    values = list(map(float, raw.split(";")))
                    self.assertEqual(
                        list(zip(values[::2], values[1::2], strict=True)), expected
                    )
                for key in (
                    "layer_height",
                    "support_top_z_distance",
                    "support_bottom_z_distance",
                ):
                    self.assertFalse(model.findall(f".//metadata[@key='{key}']"))

    def test_editable_project_with_socket_blocker(self):
        with ZipFile(PROJECT) as project:
            self.assertIsNone(project.testzip())
            self.assertFalse(any(n.endswith(".gcode") for n in project.namelist()))
            model = ET.fromstring(project.read("Metadata/model_settings.config"))
        (keycap,) = model.findall("object")
        self.assertCountEqual(
            [part.get("subtype") for part in keycap.findall("part")],
            ["normal_part", "support_blocker"],
        )
