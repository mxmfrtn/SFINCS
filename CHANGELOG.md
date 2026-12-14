# mxmfrtn/SFINCS changelog

## Unreleased

- Renamed the fork to `mxmfrtn/SFINCS` and its development branch to `dev`. Fork guides now live in [docs/fork](docs/fork/index.md) and regression cases in [tests/regression](tests/regression).
- Established an independent development branch based on Deltares SFINCS `264e7f7`. This includes Deltares’ GPU output fix (`74b1333`) for current and maximum cell volumes and cumulative infiltration.
- Added [build.sh](tests/regression/build.sh) for standalone NVIDIA OpenACC and CPU builds from a selected Git revision. Both builds run independently of MRRpy.
- Fixed rainfall-limited Green–Ampt infiltration carrying the previous flux into rain-free steps. Soil recovery continues during these steps.
- Fixed Green–Ampt first-step uptake and zero denominators on cells with zero saturated conductivity. These cells now retain their soil deficit and contribute no infiltration.
- Added [run.py](tests/regression/run.py) and five synthetic CPU/GPU regression cases. The GPU checks require device linkage, kernel launches, a live solver process on the selected device, normal completion and comparison with CPU output. All five cases passed on CPU and GPU with the solver source at `72fdcd8`.
- Documented the [Hautacam culvert tests](docs/fork/validation.md), including the toolchains tested and discharge comparisons with the official CPU reference.
- Published the three hash-verified connection fixtures, CPU reference histories and `--structures` checks. All three passed on CPU and GPU. Added a Linux GPU quick-start, locked build dependencies and a comparison with the MRRpy 1.1.1 installer.
