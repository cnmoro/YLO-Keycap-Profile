# YLO Keycap Profile

Low-profile, sculpted keycaps for **standard-height Cherry MX and compatible switches**. Eight sizes cover a 61-key ANSI 60% keyboard. All five rows share the same blank profile.

![A complete 61-key ANSI keyboard rendered from the YLO STL files](docs/YLO-ANSI60.jpg)

> **[CC BY-NC 4.0](#license)** · Personal printing is welcome. You may share and adapt YLO for noncommercial purposes with credit. Commercial sales of the files or printed keycaps are not permitted under this license.

[Download the 61-key 3MF](https://github.com/cnmoro/YLO-Keycap-Profile/raw/refs/heads/main/print/YLO-ANSI60-A1-mini-PLA.3mf) · [Download the 1U sample](https://github.com/cnmoro/YLO-Keycap-Profile/raw/refs/heads/main/print/YLO-1U-A1-mini-PLA.3mf) · [Choose a size](#choose-the-sizes) · [Download the offline 3D viewer](https://github.com/cnmoro/YLO-Keycap-Profile/raw/refs/heads/main/docs/YLO.html) · [Get the complete ZIP](https://github.com/cnmoro/YLO-Keycap-Profile/archive/refs/heads/main.zip)

The **Y** traces the two rear shoulders and the rounded front of the key. **LO** stands for *low profile*. The outline takes inspiration from [TRIFL by rutomoda](https://geekhack.org/index.php?topic=119460.0). YLO uses original geometry throughout.

The 1U key has a smooth, continuous dish with a central contact area 12.3 mm in diameter. The three points shape the rim, leaving the finger pad free of ridges. Underneath, each socket blends into the roof with a rounded transition and no radial ribs. Wider keys extend the center of the dish while preserving the curves at both ends.

## YLO Thick R3 (new option)

Choose **Thick R3** for thicker walls and a thicker roof under the dish. A curved, removable base holds the rear edge 0.80 mm above the plate to reduce flattening. Narrow side tabs connect the key to the base. Each connection measures 0.86 mm across and spans two 0.08 mm layers. The 6.25U spacebar uses a 2.30 mm long grip section with a 1.17 mm opening in each stabilizer socket.

| R3 project | Contents |
| --- | --- |
| [Try a 1U](YLO-Thick-R3/YLO-1U-R3.3mf) | One blank key |
| [Try the spacebar](YLO-Thick-R3/YLO-6.25U-R3.3mf) | One 6.25U bar |
| [Print the five stabilized keys](YLO-Thick-R3/YLO-Estabilizadores-R3.3mf) | Backspace, Enter, both Shifts and Space on one plate |
| [Print the full ANSI 60% set](YLO-Thick-R3/YLO-ANSI60-R3.3mf) | 61 keys on three plates |
| [Browse all eight sizes](YLO-Thick-R3/) | Individual 3MF projects and [bare STLs](YLO-Thick-R3/stl/) |

Open the 3MF as a project in Bambu Studio. The preset uses an A1 mini, a 0.4 mm nozzle, a Cool Plate SuperTack and PLA at 205 °C. Keep the orientation, variable layers and support blockers. Leave brim off. After cooling, hold the skirt and peel the base away one tab at a time.

**Test status.** All ten R3 projects passed slicing checks. The latest thin tabs still need physical testing. Try a single key before printing the full set.

The original YLO profile remains available. The frame instructions, estimates and rebuild steps below cover the original profile.

## Breakaway base

Each [upright print file](print/) includes a **0.20 mm U-shaped frame**. It prints in the first layer and meets the bottom chamfer through narrow **0.86 mm tabs** on the socket side. The rear edge rests directly on the plate.

The 1U keeps its three tested tabs. Wider frames have four to fifteen tabs, with no more than 8 mm between adjacent centers. The two outermost tabs stay 4 mm from the ends of the key. On the 6.25U spacebar this reduces the spacing between attachment points from 55 mm to 7.86 mm. See the [size table](#choose-the-sizes) for the count on each key.

![Upright YLO 1U from the dish and socket sides, with the three tab locations marked in red on the first layer](docs/YLO-1U-90.png)

*The colors distinguish the frame, supports and keycap in the rendering. The print uses one filament.*

**Physical tests.** An earlier 8 mm zero-gap brim held the key in place but left a raised line along the rear edge that needed sanding. The three-tab base held through the print and came away cleanly on the 1U sample using PLA on a Cool Plate SuperTack. On the 6.25U spacebar, the B-MX settings below allowed easy support removal and the bar returned freely on a CIDOO QK61 V2.

## Print a test key

1. **Open the [1U 3MF](print/YLO-1U-A1-mini-PLA.3mf) as a project in Bambu Studio.** Choose your actual plate and filament. Keep the key upright with the dish facing the front of the printer. The support blocker keeps the MX opening clear.
2. **Keep variable layer height and leave brim disabled.** The first layer is **0.20 mm**. Slice and compare the tabs on the U-shaped frame with the count in the [size table](#choose-the-sizes). On layer two the frame should disappear. An extra brim can fill the gaps and bring back the raised line.
3. **Inspect the supports.** They should reach the inside of the skirt and the outside of each socket. Check that the cross and the central dish are clear, and that the seam stays off the dish.
4. **Remove the base.** Let the plate cool. Hold the skirt, flex one end of the frame away from it and peel across the tabs one at a time. Remove the supports without levering against the thin walls of the MX cross.
5. **Check fit and return.** Fit the key gently and stop if it binds. Try the [2U](print/YLO-2U-A1-mini-PLA.3mf) to check your stabilizers and the [spacebar](print/YLO-6.25U-A1-mini-PLA.3mf) to check edge lift before committing to the full set.

<details>
<summary>Use the upright STLs with another slicer</summary>

Use the [files ending in `-90.stl`](print/) at 100% scale in millimeters. The base is part of each mesh. Preserve the supplied orientation, disable the slicer's brim and add a **support blocker** for each MX opening. The STL carries no support settings.

Each blocker is a **5.72 × 7.40 × 10.90 mm** box along X, Y and Z. With the socket side facing +Y, center the box **0.47 mm toward the dish (−Y) from the center of the entire framed STL's bounding box** and **12.05 mm above the plate**. Center one blocker on X. For widths from 2U to 2.75U, add two at X offsets of ±11.90 mm. For the 6.25U spacebar use ±50 mm. Verify the support paths through the full depth of all openings.

</details>

### MX socket fit and wall starts

A raised spot in one arm of the socket can make a key hard to install. **Stop if it binds.** Forcing it onto a switch can split a thin socket wall. Check the entry and both sides of the cross for a local bump, loose support material or a sagging bridge. The **Back** seam setting controls the seam on closed perimeters. Short, open wall paths can still start or stop at the mouth of the socket.

![One layer through the socket. The 85% setting makes two separate passes with endpoints at the mouth. The 70% setting follows the contour around both thin tips.](docs/YLO-MX-paths.png)

The updated 3MFs use **Arachne → Minimum wall width = 70%** with a 0.4 mm nozzle. This setting allows a line as narrow as 0.28 mm. It preserves the CAD dimensions and the nominal outer wall width. In a side-by-side 1U slice at 85% and 70%, Bambu Studio changed the two isolated passes into a continuous contour. We counted 36 starts or stops near the entrance of the two lateral tips at 85% and zero there at 70%. The illustration shows a single layer through those walls. These are toolpaths, so they cannot establish the cause of a blemish on an actual print.

Test one key on a spare switch. Check gentle insertion, retention, full travel and return. If the slot is still tight, compare the affected arm with the bridges and path starts in the preview and check the filament flow calibration before changing socket dimensions.

### Bambu Studio settings

**All nine projects use the B-MX settings.** Open the 3MF as a project to retain the variable layer height on every key. Studio may display the original 0.08 mm High Quality preset name. Keep the embedded overrides. Resetting the profile or selecting a fixed 0.20 mm preset changes the MX opening.

The public projects use Generic PLA and textured PEI. The successful 6.25U test used black PLA at 205 °C on a SuperTack plate. Select your own material and plate before slicing. For STL imports, apply the settings below in your slicer.

| Setting | Value |
|---|---|
| Printer and plate | Bambu Lab A1 mini, 0.4 mm nozzle, textured PEI |
| Filament | Generic PLA |
| First layer | 0.20 mm high, 0.50 mm line width, 15 mm/s walls, 20 mm/s infill |
| Variable layer height | 0.20 mm except model layers 2, 3, 90 and 91 at 0.15 mm |
| Walls | Arachne, 70% minimum wall width, 3 loops, 24 mm/s outer wall |
| Order of walls | Outer/Inner (sample B) |
| Seam | Back |
| Supports | Normal (auto), Snug, 25° threshold, MX socket blocked |
| Bottom support interface | 2 layers, 0.24 mm bottom Z distance |
| Top support interface | 3 layers, 0.16 mm top Z distance, 0.32 mm XY clearance |
| Adhesion | Built-in breakaway base, slicer brim disabled |

Count only layers of the key, excluding support-only passes. There are 91 model layers over 18 mm. The support starts on the lower inside edge of the upright key. Increasing the bottom Z distance from 0.16 to 0.24 mm made this long strip easier to release. The upper interface keeps its original gap.

The upright dish prints as an outer wall. In a paired 1U test with black PLA at 205 °C, sample B printed the outer wall first and had a clean reflection over the MX socket. The inner-first sample showed the socket outline.

For a single 1U, Bambu Studio estimated **1.48 g and about 23 minutes** including preparation. The projects are editable and contain no sliced G-code.

If the fit needs tuning, adjust `socket()` in [the generator](src/generate.py). Scaling the entire key changes the stabilizer spacing and the thickness of the base.

## Print all 61 keys

Open the [three-plate A1 mini project](print/YLO-ANSI60-A1-mini-PLA.3mf), select your filament and plate, keep **By layer** enabled and use **Slice all**. Print each plate separately. The 1U keys on plates 1 and 2 are independent groups.

| Plate | Contents | Estimated PLA | Estimated time |
|---|---|---:|---:|
| 1 | 23 × 1U | 32.54 g | 4 h 46 min |
| 2 | 23 × 1U | 32.54 g | 4 h 43 min |
| 3 | 15 wider keys, including the 6.25U spacebar | 39.54 g | 5 h 05 min |
| **Total** | **61 keys** | **≈105 g** | **14 h 33 min** |

Bambu Studio 2.9.1.70 estimates include preparation. Totals use unrounded times. All 218 tabs survived slicing. On each of the 61 keys, the outer wall printed before the adjacent inner wall on all 32 layers sampled through the center of the dish. The closest frames were about 10.5 mm apart. The outermost extrusion paths stayed at least 12.4 mm from the plate edges. All 61 switch openings, 10 stabilizer openings and central dishes were clear of support paths. Check the preview again if you rearrange parts or switch profiles.

## Choose the sizes

The set uses a 19.05 mm pitch, horizontal Enter, centered Caps Lock stem and centered 6.25U spacebar. All keys are 18 mm deep and 7.06 mm tall at the highest point. The center of the dish sits 5.62 mm above the base. Stabilizer spacing is measured center to center.

| Size | Count | Tabs per key | Position | Width | Stabilizer spacing | With base | Bare STL |
|---|---:|---:|---|---:|---:|---|---|
| 1U | 46 | 3 | Letters, numbers, Esc and punctuation | 18.00 mm | — | [3MF](print/YLO-1U-A1-mini-PLA.3mf) · [STL](print/YLO-1U-90.stl) | [STL](stl/YLO-1U.stl) |
| 1.25U | 7 | 4 | Bottom-row modifiers | 22.76 mm | — | [3MF](print/YLO-1.25U-A1-mini-PLA.3mf) · [STL](print/YLO-1.25U-90.stl) | [STL](stl/YLO-1.25U.stl) |
| 1.5U | 2 | 4 | Tab and backslash | 27.53 mm | — | [3MF](print/YLO-1.5U-A1-mini-PLA.3mf) · [STL](print/YLO-1.5U-90.stl) | [STL](stl/YLO-1.5U.stl) |
| 1.75U | 1 | 5 | Caps Lock | 32.29 mm | — | [3MF](print/YLO-1.75U-A1-mini-PLA.3mf) · [STL](print/YLO-1.75U-90.stl) | [STL](stl/YLO-1.75U.stl) |
| 2U | 1 | 5 | Backspace | 37.05 mm | 23.80 mm | [3MF](print/YLO-2U-A1-mini-PLA.3mf) · [STL](print/YLO-2U-90.stl) | [STL](stl/YLO-2U.stl) |
| 2.25U | 2 | 6 | Enter and left Shift | 41.81 mm | 23.80 mm | [3MF](print/YLO-2.25U-A1-mini-PLA.3mf) · [STL](print/YLO-2.25U-90.stl) | [STL](stl/YLO-2.25U.stl) |
| 2.75U | 1 | 7 | Right Shift | 51.34 mm | 23.80 mm | [3MF](print/YLO-2.75U-A1-mini-PLA.3mf) · [STL](print/YLO-2.75U-90.stl) | [STL](stl/YLO-2.75U.stl) |
| 6.25U | 1 | 15 | Spacebar | 118.01 mm | 100.00 mm | [3MF](print/YLO-6.25U-A1-mini-PLA.3mf) · [STL](print/YLO-6.25U-90.stl) | [STL](stl/YLO-6.25U.stl) |

The [original STLs](stl/) use the installed orientation, with the dish facing up and the rounded front pointing toward −Y. Each file in [print/](print/) uses the rear-edge-down orientation and includes the breakaway frame. The 3MF projects also include support blockers and process settings.

## Inspect the fit and travel

Download [YLO.html](docs/YLO.html) and open it locally in a browser with WebGL 2. The controls are in Portuguese. Choose a width and click **Simular ciclo completo** to watch insertion, 4 mm of travel and return. Drag the slider to inspect a position. **Corte** shows a cross section and **61 teclas** highlights every position of the selected width.

Collision checks use the full meshes. The viewer displays simplified geometry and the recorded measurements. Minimum nominal clearance was **0.45 mm to the switch housing** and **1.05 mm between keys**. At the MX cross, the smallest gap was about **0.026 mm**. Print tolerances can easily change the fit.

- [Validation method and limits, in Portuguese](docs/VALIDACAO.md) · [1,080 sampled positions](docs/motion.csv) · [Results and STL checksums](docs/verification.json)
- [Baseline slicing results for all eight sizes](docs/slicing.csv) use a Bambu Lab A1, Bambu PLA Basic, a 0.4 mm nozzle and 0.08 mm layers. This separate test sliced the keys dish-up with supports disabled. Its estimate of about 88 g for the set excludes extra purges and waste. The upright print projects have separate estimates above.

Compatibility with Choc, MX Low Profile, shrouded stems and boards with protruding LEDs remains untested.

### If the spacebar sticks

If the original spacebar returns freely and the YLO bar works on the center switch alone, check the two side sockets before forcing the bar down. Look for support residue, a bowed bar and uneven seating. A tight socket can pull a slider sideways if the centers do not line up.

At 3.6 mm travel the 6.25U clears the fixed housing by **0.48 mm** on a [plate-mounted reference](docs/spacebar-plate.json) and **0.90 mm** on the [KiSwitch reference](docs/spacebar-fit.json). These are rigid geometry checks. They cannot predict friction or spring return on a particular keyboard.

With the rear edge down, fixed 0.20 mm layers narrowed one arm of each cross to 1.20 mm in our slice. Making four layers 0.15 mm moved the layer boundaries and opened the same slot to 1.40 mm in all 71 sockets. The successful spacebar print retained the original socket geometry and stabilizer spacing. See [the layer schedule and measurements](docs/VALIDACAO.md#barra-de-625u).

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
python src/spacebar_fit.py
python src/breakaway.py
python -m unittest discover -s tests -v
python src/bundle.py
```

- Generate a single width with `python src/generate.py 1.5`. The generator writes the eight standard sizes to `stl/` when run without arguments. Run `python src/breakaway.py` to regenerate all eight upright STLs with their bases.
- Rebuild the three-plate 3MF and all individual projects with `python src/print_set.py --singles`. This uses the base-free STLs, the frame generator and the checked-in 1U process profile. Put Bambu Studio on your PATH or pass `--slicer` followed by the path to its executable. Omit `--singles` for just the complete set.
- The motion checks use the included STEP models. The first viewer build downloads Three.js 0.180.0 and verifies its SHA-256 checksum. The resulting HTML works offline.
- For the optional plate-mounted spacebar check, follow the [reference instructions](references/README.md#optional-plate-mounted-reference). To test another bare YLO spacebar use `python src/spacebar_fit.py --bar path/to/bar.stl --out build/trial.json`.
- With Bambu Studio installed, run `python src/slice_check.py` to reproduce the dish-up baseline. To reproduce the upright test, open the 3MF in Bambu Studio and slice the plate.
- Render the keyboard image with `blender -b --factory-startup -P src/render.py -- 2400` using Blender 5.2. Temporary files go in `build/`.

## License

© 2026 cnmoro. The original YLO designs, STL and 3MF files, source code, documentation and artwork are licensed under [Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/). See [LICENSE](LICENSE) for the full terms.

- **Personal printing.** Download the files, adapt them and print keycaps for your own use.
- **Noncommercial sharing.** You may share the originals and your adaptations. Credit cnmoro, link to the project and license, keep the supplied notices and indicate any changes.
- **Commercial use.** The license does not authorize selling YLO files, adaptations or printed keycaps, including keycaps sold in kits or assembled keyboards. A print shop may not offer YLO keycaps for sale in its catalog under this license.

When crediting a remix, you can use this example and replace the last sentence with a description of your changes.

> [YLO Keycap Profile](https://github.com/cnmoro/YLO-Keycap-Profile) © 2026 cnmoro, licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). I adjusted the socket clearance.

Third-party components retain their own licenses. See [Credits](#credits) below.

## Credits

The [KiSwitch reference models](references/README.md) and the Three.js viewer library are distributed under their respective MIT licenses. The repository and the offline viewer retain the third-party notices.
