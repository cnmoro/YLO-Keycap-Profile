"""Run the installed Bambu Studio through CodeSculpt. Do not ship printer-specific G-code."""

import csv
import json
import subprocess

from generate import BUILD, DIST, ROOT, UNITS, label
from layout import COUNTS


def check():
    BUILD.mkdir(exist_ok=True)
    rows = []
    for u in UNITS:
        name = label(u)
        out = BUILD / (name + ".gcode")
        cmd = [
            "codesculpt",
            "slice",
            str(DIST / (name + ".stl")),
            "--slicer",
            "bambu",
            "--printer",
            "Bambu Lab A1 0.4 nozzle",
            "--process",
            "0.08mm High Quality @BBL A1",
            "--filament",
            "Bambu PLA Basic",
            "--out",
            str(out),
            "--json",
            "--timeout",
            "100",
        ]
        result = json.loads(subprocess.check_output(cmd))
        assert result["ok"] and result["layers"] > 0
        g = out.read_text(encoding="utf8")
        assert "; enable_support = 0" in g and "; FEATURE: Support" not in g
        assert "; FEATURE: Bridge" in g
        print(name, result["summary"], result["warnings"], flush=True)
        rows.append(
            [
                name,
                COUNTS[u],
                result["layers"],
                result["grams"],
                0,
                result["time"],
                ", ".join(result["warnings"]),
            ]
        )
    with (ROOT / "docs" / "slicing.csv").open("w", newline="", encoding="utf8") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(
            [
                "part",
                "quantity",
                "layers",
                "PLA_g_single",
                "support_enabled",
                "single_part_time",
                "warnings",
            ]
        )
        wr.writerows(rows)


if __name__ == "__main__":
    check()
