# YLO Keycap Profile

Low-profile, sculpted keycaps for **standard-height Cherry MX and compatible switches**. Eight sizes cover a 61-key ANSI 60% keyboard. All five rows share the same blank profile.

![A complete 61-key ANSI keyboard rendered from the YLO STL files](docs/YLO-ANSI60.jpg)

[Download the 61-key 3MF](https://github.com/cnmoro/YLO-Keycap-Profile/raw/refs/heads/main/print/YLO-ANSI60-A1-mini-PLA.3mf) · [Download the 1U sample](https://github.com/cnmoro/YLO-Keycap-Profile/raw/refs/heads/main/print/YLO-1U-A1-mini-PLA.3mf) · [Browse all eight STLs](stl/) · [Download the offline 3D viewer](https://github.com/cnmoro/YLO-Keycap-Profile/raw/refs/heads/main/docs/YLO.html) · [Get the complete ZIP](https://github.com/cnmoro/YLO-Keycap-Profile/archive/refs/heads/main.zip)

The **Y** traces the two rear shoulders and the rounded front of the key. **LO** stands for *low profile*. The outline takes inspiration from [TRIFL by rutomoda](https://geekhack.org/index.php?topic=119460.0). YLO uses original geometry throughout.

The 1U key has a smooth, continuous dish with a central contact area 12.3 mm in diameter. The three points shape the rim, leaving the finger pad free of ridges. Underneath, each socket blends into the roof with a rounded transition and no radial ribs. Wider keys extend the center of the dish while preserving the curves at both ends.

## Print a 1U test key

Start with the **rear edge on the build plate**. The dish stands vertically, facing the front of the printer. This puts the plate texture on the back of the key and keeps the finger surface clear of supports. Of the five angles tested from 70° to 90°, the upright position gave the largest first-layer contact area.

![Two views of one upright YLO keycap. The dish faces forward on the left. The rear view on the right shows supports around the open MX socket.](docs/YLO-1U-90.png)

*Two views of the same print. Orange highlights the support and brim paths from the slicer. The project uses one filament.*

1. **Choose a file.** In Bambu Studio, open the [A1 mini PLA 3MF](print/YLO-1U-A1-mini-PLA.3mf) as a project to keep the orientation, print settings and MX support blocker. Select your filament and plate. For another slicer, use the [upright STL](print/YLO-1U-90.stl) at 100% scale in millimeters and add a support blocker over the cross-shaped opening yourself.
2. **Check bed adhesion before printing.** Under **Others → Bed adhesion**, check for **Outer brim only**, **8 mm** width and **0 mm** brim–object gap. Slice the plate and look for a continuous band touching the base on layer one. If you see **Auto** or the band is missing, recheck the process settings and slice again.
3. **Inspect the supports.** Keep the socket open through its full depth. Supports should reach the outside of the socket and the inside of the skirt. Check the thin walls near the ends of the cross, which narrow to about 0.51 mm. Keep the seam off the dish.
4. **Check the fit.** Let the part cool. The zero-gap brim may need trimming along the rear edge. Remove the supports, then gently fit the key to a switch. Stop if it binds. Check retention, full travel and return before printing more. Try a 2U key next to check your stabilizers.

<details>
<summary>Recreate the MX support blocker in another slicer</summary>

Keep the upright STL in its supplied orientation. Add a box as a **support blocker** measuring **5.72 × 7.40 × 10.90 mm** along X, Y and Z. Center it left to right, 2.43 mm toward the socket side (+Y) from the center of the key's bounding box. Place the box center 12.05 mm above the plate. It extends above the cross to keep support columns for the upper rim from growing inside the socket. Check the sliced paths after changing any support settings.

</details>

### Bambu Studio settings for the 1U sample

| Setting | Value |
|---|---|
| Printer and plate | Bambu Lab A1 mini, 0.4 mm nozzle, textured PEI |
| Filament | Generic PLA |
| First layer | 0.20 mm high, 0.50 mm line width, 15 mm/s walls, 20 mm/s infill |
| Remaining layers | 0.08 mm |
| Walls | Arachne, 3 loops, 24 mm/s outer wall |
| Seam | Back |
| Supports | Normal (auto), Snug, 25° threshold, MX socket blocked |
| Support interface | 3 top layers, 0.16 mm top Z distance, 0.32 mm XY clearance |
| Adhesion | Outer brim only, 8 mm width, 0 mm gap |

Bambu Studio estimated **1.53 g of PLA and about 44 minutes** for one key including preparation. Reopening and slicing the project confirmed that the MX cavity and the central dish were clear of support paths. The project contains no sliced G-code. The revised brim still needs a physical adhesion test. Fit, comfort and durability also need testing.

If the fit needs tuning, adjust `socket()` in [the generator](src/generate.py). Scaling the entire key changes the stabilizer spacing. For longer keys, check that bridges cross the short span, especially on the spacebar.

## Print all 61 keys

Open the [three-plate A1 mini project](print/YLO-ANSI60-A1-mini-PLA.3mf) in Bambu Studio as a project. It uses Generic PLA, textured PEI, a 0.4 mm nozzle and the same upright process as the sample. Select your filament and plate, keep **By layer** enabled and use **Slice all**. Print each plate separately. The 1U keys on plates 1 and 2 are independent groups.

| Plate | Contents | Estimated PLA | Estimated time |
|---|---|---:|---:|
| 1 | 23 × 1U | 33.7 g | 10 h 03 min |
| 2 | 23 × 1U | 33.7 g | 10 h 01 min |
| 3 | 15 wider keys, including the 6.25U spacebar | 41.0 g | 10 h 14 min |
| **Total** | **61 keys** | **108.4 g** | **30 h 18 min** |

The spacebar sits near the center of plate 3. Each of the 61 switch sockets and 10 stabilizer sockets has a support blocker. In the Bambu Studio 2.9.1.70 slice, adjacent parts had at least 10.1 mm of clearance including brims and supports. The outermost keycap paths stayed more than 9 mm from the plate edges. Inspect the first layer again if you rearrange parts or switch profiles. The full set has been checked in the slicer and still needs a physical print test.

## Choose the sizes

The set uses a 19.05 mm pitch, horizontal Enter, centered Caps Lock stem and centered 6.25U spacebar. All keys are 18 mm deep and 7.06 mm tall at the highest point. The center of the dish sits 5.62 mm above the base. Stabilizer spacing is measured center to center.

| STL | Count | Position | Width | Stabilizer spacing |
|---|---:|---|---:|---:|
| [1U](stl/YLO-1U.stl) | 46 | Letters, numbers, Esc and punctuation | 18.00 mm | — |
| [1.25U](stl/YLO-1.25U.stl) | 7 | Bottom-row modifiers | 22.76 mm | — |
| [1.5U](stl/YLO-1.5U.stl) | 2 | Tab and backslash | 27.53 mm | — |
| [1.75U](stl/YLO-1.75U.stl) | 1 | Caps Lock | 32.29 mm | — |
| [2U](stl/YLO-2U.stl) | 1 | Backspace | 37.05 mm | 23.80 mm |
| [2.25U](stl/YLO-2.25U.stl) | 2 | Enter and left Shift | 41.81 mm | 23.80 mm |
| [2.75U](stl/YLO-2.75U.stl) | 1 | Right Shift | 51.34 mm | 23.80 mm |
| [6.25U](stl/YLO-6.25U.stl) | 1 | Spacebar | 118.01 mm | 100.00 mm |

The files in [stl/](stl/) use the installed orientation, with the dish facing up and the rounded front pointing toward −Y. The [print/](print/) folder contains the upright 1U sample and the complete three-plate project.

## Inspect the fit and travel

Download [YLO.html](docs/YLO.html) and open it locally in a browser with WebGL 2. The controls are in Portuguese. Choose a width and click **Simular ciclo completo** to watch insertion, 4 mm of travel and return. Drag the slider to inspect a position. **Corte** shows a cross section and **61 teclas** highlights every position of the selected width.

Collision checks use the full meshes. The viewer displays simplified geometry and the recorded measurements. Minimum nominal clearance was **0.45 mm to the switch housing** and **1.05 mm between keys**. At the MX cross, the smallest gap was about **0.026 mm**. Print tolerances can easily change the fit.

- [Validation method and limits, in Portuguese](docs/VALIDACAO.md) · [1,080 sampled positions](docs/motion.csv) · [Results and STL checksums](docs/verification.json)
- [Baseline slicing results for all eight sizes](docs/slicing.csv) use a Bambu Lab A1, Bambu PLA Basic, a 0.4 mm nozzle and 0.08 mm layers. This separate test sliced the keys dish-up with supports disabled. Its estimate of about 88 g for the set excludes extra purges and waste. The upright print projects have separate estimates above.

Compatibility with Choc, MX Low Profile, shrouded stems and boards with protruding LEDs remains untested.

## Rebuild the files

Install Python 3.12, [uv](https://github.com/astral-sh/uv) and the native [CodeSculpt 0.7.0 CLI](https://github.com/AmChuri/codesculpt/releases/tag/v0.7.0). Put `codesculpt` on your PATH. From the repository root, create the environment and install the dependencies, including Manifold.

```sh
uv venv --python 3.12
uv pip install -r requirements.txt
```

Activate the environment with `.\.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` in Bash, then run the following commands.

```sh
python src/generate.py
python src/verify.py
python -m unittest discover -s tests -v
python src/bundle.py
```

- Generate a single width with `python src/generate.py 1.5`. The generator writes the eight standard sizes to `stl/` when run without arguments. The upright print files are separate exports.
- To rebuild the full print project from the STLs and the 1U profile, run `python src/print_set.py` with Bambu Studio on your PATH, or pass `--slicer` followed by the path to its executable.
- The motion checks use the included STEP models. The first viewer build downloads Three.js 0.180.0 and verifies its SHA-256 checksum. The resulting HTML works offline.
- With Bambu Studio installed, run `python src/slice_check.py` to reproduce the dish-up baseline. To reproduce the upright test, open the 3MF in Bambu Studio and slice the plate.
- Render the keyboard image with `blender -b --factory-startup -P src/render.py -- 2400` using Blender 5.2. Temporary files go in `build/`.

## Credits

The [KiSwitch reference models](references/README.md) and the Three.js viewer library are distributed under their respective MIT licenses. The repository and the offline viewer retain the third-party notices.
