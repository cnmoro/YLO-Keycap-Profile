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
            "layer_height": "0.08",
            "enable_support": "1",
            "support_type": "normal(auto)",
            "support_style": "snug",
            "support_threshold_angle": "25",
            "wall_generator": "arachne",
            "wall_sequence": "outer wall/inner wall",
            "min_bead_width": "70%",
            "seam_position": "back",
        }
        for name, value in expected.items():
            with self.subTest(setting=name):
                self.assertIn(name, overrides)
                self.assertEqual(config[name], value)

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
