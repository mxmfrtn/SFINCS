# mxmfrtn/SFINCS changelog

## Unreleased

- Renamed the fork to `mxmfrtn/SFINCS` and its development branch to `dev`. Fork guides now live in [docs/fork](docs/fork/index.md) and regression cases in [tests/regression](tests/regression).
- Established an independent development branch based on Deltares SFINCS `264e7f7`. The upstream GPU synchronization correction is included in this baseline.
- Documented standalone compilation, optional MRRpy integration and the evidence required to verify GPU execution.
- Fixed rainfall-limited Green–Ampt infiltration carrying the previous flux into rain-free steps. Soil recovery continues during these steps.
- Fixed Green–Ampt first-step uptake and zero denominators on cells with zero saturated conductivity. These cells now retain their soil deficit and contribute no infiltration.
- Added five [synthetic regressions](docs/fork/validation.md) and isolated Linux build scripts. CPU validation passed without MRRpy. GPU compilation passed and device tests remain pending.
