# Reference hardware

The three STEP files in this directory are unmodified copies from the [KiSwitch library](https://github.com/kiswitch/kiswitch/tree/aefcf65038d48d2666ff14530d482be3c350fa6e/library/3dmodels/3d-library.3dshapes/) at revision `aefcf65038d48d2666ff14530d482be3c350fa6e`.

| File | Use |
|---|---|
| [SW_Cherry_MX_PCB.stp](SW_Cherry_MX_PCB.stp) | Central switch |
| [Stabilizer_Cherry_MX_2.00u.stp](Stabilizer_Cherry_MX_2.00u.stp) | Backspace, Enter and both Shift keys |
| [Stabilizer_Cherry_MX_6.25u.stp](Stabilizer_Cherry_MX_6.25u.stp) | Spacebar |

Copyright © 2019–2022 keyswitch-kicad-library contributors. The STEP files and the simplified meshes derived from them for the viewer are distributed under the project's [MIT license](LICENSE-MIT).

The offline viewer also includes Three.js 0.180.0, copyright © 2010–2025 Three.js authors, under the MIT license. The HTML file contains both notices. Each notice applies to its respective third-party components.

## Optional plate-mounted reference

The [6.25U plate-mount assembly by koktoh](https://github.com/koktoh/keyswitch_model/blob/2b6bcfac0032f1547e27b18b9a897e065e544b37/stabilizer/plate_mount/step/stabilizer_6_25u.step) is a separate [CC BY-NC-SA 4.0](https://github.com/koktoh/keyswitch_model/blob/2b6bcfac0032f1547e27b18b9a897e065e544b37/README.md#license) reference. Only the numerical measurements are included here. The model is an example of the mounting style, with no claim of a match to a specific keyboard.

After generating the baseline results, save the [original STEP file](https://raw.githubusercontent.com/koktoh/keyswitch_model/2b6bcfac0032f1547e27b18b9a897e065e544b37/stabilizer/plate_mount/step/stabilizer_6_25u.step) as `build/stabilizer_6_25u.step`. Run the following command from the repository root.

```sh
python src/spacebar_fit.py --plate-step build/stabilizer_6_25u.step
```

The script checks the SHA-256 digest before interpreting the STEP solid order, uses a temporary mesh directory and writes [spacebar-plate.json](../docs/spacebar-plate.json). The default run without `--plate-step` uses the bundled KiSwitch 6.25U and writes [spacebar-fit.json](../docs/spacebar-fit.json). Use the binary download to preserve line endings.
