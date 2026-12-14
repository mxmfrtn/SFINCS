# mxmfrtn/SFINCS documentation

The `dev` branch adds a standalone Linux build of a selected SFINCS revision for NVIDIA GPUs and a regression runner that checks device execution against CPU output. It also corrects two Green–Ampt losses in Deltares baseline `264e7f7`: continuing infiltration after rain stops and uptake by impermeable cells on the first wet step.

Both targets compiled and the five CPU cases passed. GPU tests of this source are pending. The validation guide includes the earlier Hautacam build comparison that established which tested toolchain ran the circular and rectangular culverts successfully.

The original [SFINCS manual](https://sfincs.readthedocs.io/en/latest/) describes model inputs, physical processes and outputs.

| Topic | Guide |
|---|---|
| Build a local executable or synchronize with Deltares | [Development](development.md) |
| Configure OpenACC and verify execution on NVIDIA hardware | [GPU use](gpu.md) |
| Compare the Hautacam culvert results and reproduce the fork’s infiltration tests | [Validation](validation.md) |
| Check where the evidence is incomplete | [Known limitations](known-limitations.md) |
| Understand the baseline and numerical choices | [Decisions](decisions.md) |
| Cite the software and check licence terms | [Acknowledgements](acknowledgements.md) |

[Changelog](../../CHANGELOG.md) · [Roadmap](../../ROADMAP.md)
