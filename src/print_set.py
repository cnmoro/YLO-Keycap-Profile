"""Build Bambu Studio projects for upright YLO keys with variable-tab breakaway bases."""

import argparse
import json
import re
import shutil
import subprocess
import tempfile
import uuid
import xml.etree.ElementTree as ET
from collections import Counter
from itertools import combinations
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
import trimesh as tm

from breakaway import HALF_HEIGHT, PRINT, REAR_DOWN, upright
from generate import UNITS, label, mounts
from layout import COUNTS

SAMPLE = PRINT / "YLO-1U-A1-mini-PLA.3mf"
OUTPUT = PRINT / "YLO-ANSI60-A1-mini-PLA.3mf"
NAMES = ("01 - 1U A (23)", "02 - 1U B (23)", "03 - Modifiers + Space (15)")
# Bambu Studio arranges three 180 mm plates on a 2 x 2 grid with a 20% gap.
ORIGINS = [(0, 0), (216, 0), (0, -216)]
ONES = [(1,) * 4] * 5 + [(1,) * 3]
WIDE = [
    (1.25, 1.25, 1.25),
    (1.25, 1.25, 1.25),
    (6.25,),
    (2.25, 2.75),
    (2, 1.25, 2.25),
    (1.5, 1.75, 1.5),
]
SETTINGS = "Metadata/project_settings.config"
MODEL_CONFIG = "Metadata/model_settings.config"
MODEL = "3D/3dmodel.model"
HEIGHTS = "Metadata/layer_heights_profile.txt"
# B-MX, tested on the upright 18 mm body. These (Z, layer height) knots
# shift the boundaries at the socket to 8.30 and 9.70 mm. Only model
# layers 2, 3, 90 and 91 are 0.15 mm. The detachable frame stays at 0.20.
MX_LAYERS = (
    (0.00, 0.20),
    (0.20, 0.20),
    (0.21, 0.15),
    (0.41, 0.15),
    (0.48, 0.20),
    (17.60, 0.20),
    (17.68, 0.15),
    (18.00, 0.15),
)


def layer_profiles(count):
    # Bambu indexes the shared objects from 1, independently of their
    # resource IDs. All instances of the same object inherit its profile.
    curve = ";".join(f"{z:.6f};{h:.6f}" for z, h in MX_LAYERS)
    return "".join(f"object_id={i}|{curve}\n" for i in range(1, count + 1)).encode()


def placement(meshes):
    # The frame spans Y = -4.7 to +10.5 relative to the upright key center.
    plates = []
    for rows in (ONES, ONES, WIDE):
        plate = []
        for row, sizes in enumerate(rows):
            widths = [float(meshes[u].extents[0]) for u in sizes]
            gap = 12.8 if sizes[0] == 1 else 10.5
            x = (180 - sum(widths) - gap * (len(sizes) - 1)) / 2
            for u, width in zip(sizes, widths):
                plate.append((u, x + width / 2, 17.1 + row * 28))
                x += width + gap
        plates.append(plate)
    assert Counter(u for plate in plates for u, _, _ in plate) == COUNTS
    for plate in plates:
        boxes = []
        for u, x, y in plate:
            w, h, _ = meshes[u].extents
            y += 2.9
            a, b = w / 2, h / 2
            assert min(x - a, y - b, 180 - x - a, 180 - y - b) >= 8
            boxes.append((x, y, a, b))
        for (x, y, a, b), (X, Y, A, B) in combinations(boxes, 2):
            assert max(abs(x - X) - a - A, abs(y - Y) - b - B) >= 10.49
    return plates


def meta(node, key, value):
    ET.SubElement(node, "metadata", key=key, value=str(value))


def mesh_xml(ident, mesh):
    vertices = "".join(
        f'<vertex x="{x:.9g}" y="{y:.9g}" z="{z:.9g}"/>\n' for x, y, z in mesh.vertices
    )
    triangles = "".join(
        f'<triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a, b, c in mesh.faces
    )
    return (
        f'<object id="{ident}" p:UUID="{uuid.uuid4()}" type="model">'
        f"<mesh><vertices>{vertices}</vertices><triangles>{triangles}</triangles></mesh></object>"
    )


def print_settings(template):
    settings = json.loads(template.read(SETTINGS))
    # Use two narrower, continuous paths around the thin outer ends of
    # the MX cross. Do not resize the socket or move the seam off the skirt.
    overrides = {
        "brim_type": "no_brim",
        "brim_width": "0",
        "min_bead_width": "70%",
        "initial_layer_print_height": "0.2",
        "layer_height": "0.2",
        # The support starts on the lower inside edge of the upright key.
        # Give that interface more clearance without moving its upper face.
        "support_bottom_z_distance": "0.24",
        "support_top_z_distance": "0.16",
        "support_interface_bottom_layers": "2",
        "support_interface_top_layers": "3",
        # The upright dish is an outer wall. Deposit it before the adjacent
        # inner wall, as in the black PLA 1U comparison (sample B).
        "wall_sequence": "outer wall/inner wall",
    }
    settings.update(overrides)
    modified = settings["different_settings_to_system"]
    modified[0] = ";".join(sorted(set(modified[0].split(";")) | overrides.keys()))
    return settings


def source_project(template, dest, meshes, single=None):
    plates = placement(meshes) if single is None else [[(single, 90, 87.1)]]
    title = "YLO ANSI 60%" if single is None else label(single)
    config = ET.Element("config")
    parts, ids = [], {}
    number = 0
    # Each plate needs its own first instance of every shared object. Bambu
    # Studio can omit plates containing only linked copies from All Plates Stats.
    groups = dict.fromkeys(
        (i, u) for i, plate in enumerate(plates) for u, _, _ in plate
    )
    for plate_index, u in groups:
        # Position blockers in the original MX coordinate system.
        mesh = meshes[u].copy().apply_transform(np.linalg.inv(REAR_DOWN))
        components = []
        items = [(mesh, "normal_part", label(u))]
        for x in mounts(u):
            box = tm.creation.box(extents=[5.72, 10.9, 7.4])
            box.apply_translation([x, -3.05, 1.1])
            items.append((box, "support_blocker", f"MX blocker {x:+g} mm"))
        ids[plate_index, u] = number + len(items) + 1
        node = ET.SubElement(config, "object", id=str(ids[plate_index, u]))
        meta(node, "name", label(u))
        meta(node, "extruder", 1)
        for solid, kind, name in items:
            number += 1
            parts.append(mesh_xml(number, solid))
            components.append(
                f'<component objectid="{number}" p:UUID="{uuid.uuid4()}" '
                'transform="1 0 0 0 1 0 0 0 1 0 0 0"/>'
            )
            part = ET.SubElement(node, "part", id=str(number), subtype=kind)
            meta(part, "name", name)
            meta(part, "matrix", "1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1")
            meta(part, "extruder", 1)
        number += 1
        parts.append(
            f'<object id="{number}" type="model" p:UUID="{uuid.uuid4()}" '
            f'name="{label(u)}"><components>{"".join(components)}</components></object>'
        )
    builds = []
    counts = Counter()
    for i, plate in enumerate(plates):
        dx, dy = ORIGINS[i]
        node = ET.SubElement(config, "plate")
        meta(node, "plater_id", i + 1)
        meta(node, "plater_name", NAMES[i] if single is None else title)
        meta(node, "locked", "false")
        meta(node, "filament_map_mode", "Auto For Flush")
        for u, x, y in plate:
            # Rear edge on the bed, dish toward -Y, sockets toward +Y.
            h = HALF_HEIGHT
            transform = f"-1 0 0 0 0 -1 0 -1 0 {x + dx:.7f} {y + dy + h:.7f} 9"
            builds.append(
                f'<item objectid="{ids[i, u]}" p:UUID="{uuid.uuid4()}" '
                f'transform="{transform}" printable="1"/>'
            )
            inst = ET.SubElement(node, "model_instance")
            meta(inst, "object_id", ids[i, u])
            meta(inst, "instance_id", counts[i, u])
            meta(inst, "identify_id", 500 + len(builds))
            counts[i, u] += 1
    with (
        ZipFile(template) as base,
        ZipFile(dest, "w", ZIP_DEFLATED, compresslevel=1) as out,
    ):
        with ZipFile(SAMPLE) as generic:
            head = generic.read(MODEL).decode().split("<resources>")[0]
        head = re.sub(
            r'<metadata name="Title">.*?</metadata>',
            f'<metadata name="Title">{title}</metadata>',
            head,
        )
        model = (
            head
            + "<resources>"
            + "".join(parts)
            + "</resources>"
            + f'<build p:UUID="{uuid.uuid4()}">'
            + "".join(builds)
            + "</build></model>"
        )
        out.writestr(MODEL, model)
        out.writestr(
            MODEL_CONFIG, ET.tostring(config, encoding="utf-8", xml_declaration=True)
        )
        out.writestr("[Content_Types].xml", base.read("[Content_Types].xml"))
        settings = print_settings(base)
        out.writestr(SETTINGS, json.dumps(settings))
        out.writestr(HEIGHTS, layer_profiles(len(groups)))
        out.writestr(
            "_rels/.rels",
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel-1" '
            'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
            "</Relationships>",
        )


def build(template, target, slicer, meshes, single=None):
    # Let Bambu Studio serialize native components, preview images and plate mappings.
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "profiles").mkdir()
        src, native = work / "YLO.3mf", work / "plates.3mf"
        source_project(template, src, meshes, single)
        subprocess.run(
            [
                str(slicer),
                "--datadir",
                str(work / "profiles"),
                "--export-3mf",
                str(native),
                str(src),
            ],
            cwd=work,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            check=True,
        )
        with ZipFile(native) as project, ZipFile(template) as sample:
            config = ET.fromstring(project.read(MODEL_CONFIG))
            assert project.read(HEIGHTS) == layer_profiles(
                len(config.findall("object"))
            )
            assert [
                len(p.findall("model_instance")) for p in config.findall("plate")
            ] == ([23, 23, 15] if single is None else [1])
            original = print_settings(sample)
            assert original["printer_settings_id"] == "Bambu Lab A1 mini 0.4 nozzle"
            assert original["print_sequence"] == "by layer"
            assert original["wall_generator"] == "arachne"
            assert original["wall_sequence"] == "outer wall/inner wall"
            assert original["initial_layer_print_height"] == "0.2"
            assert "brim_type" in original["different_settings_to_system"][0].split(";")
            settings = json.loads(project.read(SETTINGS))
            for key in (
                "different_settings_to_system",
                "filament_settings_id",
                "curr_bed_type",
                *original["different_settings_to_system"][0].split(";"),
            ):
                assert settings[key] == original[key], key
            # Native exports can repeat the production UUID on instances of a shared mesh.
            model = re.sub(
                rb'(<item [^>]*?p:UUID=")[^"]+"',
                lambda match: match[1] + str(uuid.uuid4()).encode() + b'"',
                project.read(MODEL),
            )
            assert len(ET.fromstring(model).findall(".//{*}item")) == (
                sum(COUNTS.values()) if single is None else 1
            )
            target.parent.mkdir(parents=True, exist_ok=True)
            with ZipFile(target, "w", ZIP_DEFLATED, compresslevel=5) as out:
                for n in project.namelist():
                    assert not n.endswith(".gcode")
                    out.writestr(n, model if n == MODEL else project.read(n))
    print(target, flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--slicer", default=shutil.which("bambu-studio") or "bambu-studio")
    ap.add_argument("--sample", type=Path, default=SAMPLE)
    ap.add_argument("--out", type=Path)
    ap.add_argument(
        "--singles",
        action="store_true",
        help="Also save a separate project for each size beside the set.",
    )
    args = ap.parse_args()
    if args.sample != SAMPLE and args.out is None:
        ap.error("Use --out for a custom print profile.")
    target = args.out or OUTPUT
    if args.singles and "YLO-ANSI60" not in target.name:
        ap.error("With --singles the output filename must contain YLO-ANSI60.")
    meshes = {u: upright(u) for u in UNITS}
    build(args.sample, target, args.slicer, meshes)
    if args.singles:
        for u in UNITS:
            path = target.with_name(target.name.replace("YLO-ANSI60", label(u)))
            build(args.sample, path, args.slicer, meshes, u)
