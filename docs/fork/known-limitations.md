# Known limitations

These observations come from earlier Hautacam experiments unless explicitly identified in the [current validation record](validation.md). They do not establish behavior on every revision, grid or compiler.

- **Horton water supply.** A ponded no-rain case gave 4 mm/h uptake on both targets. The method can use standing and routed water. Whether full-cell uptake is physically appropriate depends on the model. Green–Ampt here is rainfall-limited.
- **Horton restart.** A type-6 binary readback using a −1,800 s clock followed a fresh decay curve. Domain initialization reads the clock before infiltration initialization allocates and zeros it. The call order persists at `264e7f7`. Other restart formats and methods require separate tests.
- **Signed storage.** Continuing infiltration can drive dry cells negative while an integrated budget still closes. Inspect the storage at the forcing transition separately. Boundary-sensitive deficits and continuity discrepancies in larger hydraulic models remain unresolved. Do not clip deficits in diagnostics.
- **Culverts.** The [Hautacam GPU comparisons](validation.md) cover full-barrel, outlet-control flow for circular and rectangular culverts and a separate simple connection. Partial flow and inlet control still need dedicated tests. HydroMT-SFINCS 2.0.0 lacked a detailed writer for those barrel inputs.
- **Device evidence.** Library mismatches, missing OpenACC notifications and short process lifetimes can prevent verification. See [GPU diagnostics](gpu.md). Compilation and historical traces cannot certify a new executable.
- **Coverage.** The standalone Linux regressions exercise quadtree subgrid inputs. Regular grids, quadtree without subgrid, the external upstream testbed, Windows ifx, GNU builds of this fork and new GPU executions remain unverified. The same Green–Ampt routine serves both grid paths. Negative conductivity is outside the tested domain and can enter square roots during initialization.
