"""Mesh the three pinned KiSwitch STEP references. No scale or fit alterations."""

import hashlib

import numpy as np
import trimesh as tm

from generate import BUILD, ROOT

FILES = {
    0: "SW_Cherry_MX_PCB",
    2: "Stabilizer_Cherry_MX_2.00u",
    3: "Stabilizer_Cherry_MX_6.25u",
}
CACHE = BUILD / "cad"
OFFSET = np.array([0.0070866, 0.0070866, 0.0074804])
SEAT = 11.75
STROKE = 4.0


def tessellate(k, path, *, directory=CACHE):
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.STEPControl import STEPControl_Reader
    from OCP.StlAPI import StlAPI_Writer
    from OCP.TopAbs import TopAbs_SOLID
    from OCP.TopExp import TopExp_Explorer

    reader = STEPControl_Reader()
    assert reader.ReadFile(str(path)) == IFSelect_RetDone
    reader.TransferRoots()
    exp = TopExp_Explorer(reader.OneShape(), TopAbs_SOLID)
    idx = 0
    while exp.More():
        # The spring is internal to the plunger and is not a cap-contact surface.
        if k != 0 or idx != 5:
            solid = exp.Current()
            BRepMesh_IncrementalMesh(solid, 0.003, False, 0.075, False).Perform()
            w = StlAPI_Writer()
            w.ASCIIMode = False
            assert w.Write(solid, str(directory / f"cad{k}_{idx}.stl"))
        idx += 1
        exp.Next()
    assert idx == (7 if k == 0 else 5)


def hardware(k):
    CACHE.mkdir(exist_ok=True, parents=True)
    path = ROOT / "references" / (FILES[k] + ".stp")
    signature = hashlib.sha256(path.read_bytes()).hexdigest()
    marker = CACHE / f"cad{k}.sha256"
    if not marker.exists() or marker.read_text() != signature:
        tessellate(k, path)
        marker.write_text(signature)
    pieces = {}
    for j in range(7 if k == 0 else 5):
        if k == 0 and j == 5:
            continue
        m = tm.load(CACHE / f"cad{k}_{j}.stl")
        if k == 0:
            m.apply_translation(OFFSET)
        pieces[j] = m
    assert abs(pieces[2 if k == 0 else 1].bounds[1, 2] - (SEAT + 3.70)) < 0.0001
    return pieces


def wire_pivot(wire):
    pivot = wire.section([1, 0, 0], [0, 0, 0]).bounds.mean(axis=0)
    arm = wire.vertices[wire.vertices[:, 1].argmax()]
    return pivot, arm


def wire_transform(pivot, arm, stroke):
    # Rotate the bar about its long axis. Match the vertical displacement of the arm tip.
    y, z = (arm - pivot)[1:]
    rot = np.arcsin((z - stroke) / np.hypot(y, z)) - np.arctan2(z, y)
    return tm.transformations.rotation_matrix(rot, [1, 0, 0], point=pivot)
