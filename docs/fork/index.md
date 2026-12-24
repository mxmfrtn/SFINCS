# mxmfrtn/SFINCS documentation

The `dev` branch adds a standalone Linux build of a selected SFINCS revision for NVIDIA GPUs and a regression runner that checks device execution against CPU output. It also corrects two Green–Ampt losses in Deltares baseline `20eb822` — continuing infiltration after rain stops and uptake by impermeable cells on the first wet step.

Weather interpolation uses NetCDF sample centres. Review the [rainfall and river checks](../input_forcing.rst) before upgrading. All 52 cases passed on CPU and GPU with solver source tree `fa1e961`, including 17 expected startup rejections per target. The six interface cases cover NetCDF timing, wave statistics and bed changes through the Basic Model Interface (BMI). Coupled models should check the [BMI migration notes](development.md) before upgrading.

The original [SFINCS manual](https://sfincs.readthedocs.io/en/latest/) describes model inputs, physical processes and outputs.

| Topic | Guide |
|---|---|
| Build a local executable or synchronize with Deltares | [Development](development.md) |
| Configure OpenACC and verify execution on NVIDIA hardware | [GPU use](gpu.md) |
| Reproduce the CPU and GPU cases and compare results with earlier builds | [Validation](validation.md) |
| Check where the evidence is incomplete | [Known limitations](known-limitations.md) |
| Understand the baseline and numerical choices | [Decisions](decisions.md) |
| Cite the software and check licence terms | [Acknowledgements](acknowledgements.md) |

[Changelog](../../CHANGELOG.md) · [Roadmap](../../ROADMAP.md)
