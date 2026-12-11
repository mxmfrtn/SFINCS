# Known limitations

These observations come from earlier Hautacam experiments unless explicitly identified in the [current validation record](validation.md). They do not establish behavior on every revision, grid or compiler.

- **Horton water supply.** A ponded no-rain case gave 4 mm/h uptake on both targets. The method can use standing and routed water. Whether full-cell uptake is physically appropriate depends on the model. Green–Ampt here is rainfall-limited.
- **Horton restart.** A type-6 binary readback using a −1,800 s clock followed a fresh decay curve. Domain initialization reads the clock before infiltration initialization allocates and zeros it. The call order persists at `264e7f7`. Other restart formats and methods require separate tests.
- **Signed storage.** Continuing infiltration can drive dry cells negative while an integrated budget still closes. Inspect the storage at the forcing transition separately. Boundary-sensitive deficits and continuity discrepancies in larger hydraulic models remain unresolved. Do not clip deficits in diagnostics.
- **Culverts.** Three synthetic structure cases exited with signal 11 on earlier NVIDIA 25.3 builds. The same release passed those cases with SDK 26.11 and CUDA 13.4, including circular and rectangular full-barrel, outlet-control flows. The compiler, toolkit and libraries changed together. These tests neither isolate a compiler bug nor qualify every hydraulic regime. HydroMT-SFINCS 2.0.0 lacked a detailed writer for those barrel inputs.
- **Device evidence.** Library mismatches, missing OpenACC notifications and short process lifetimes can prevent verification. See [GPU diagnostics](gpu.md). Compilation and historical traces cannot certify a new executable.
