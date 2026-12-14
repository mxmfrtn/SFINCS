# mxmfrtn/SFINCS roadmap

1. Complete the standalone GPU comparisons against the verified CPU cases. Check the historical output failure, upstream synchronization and both Green–Ampt corrections.
2. Isolate type-6 Horton restart initialization with continuous and restarted controls.
3. Trace signed storage and continuity discrepancies across forcing transitions, wetting fronts and boundaries.
4. Repeat the Hautacam circular and rectangular culvert and simple connection cases on the current fork GPU build. Extend the barrel tests to partial flow and inlet control, and compare toolchains before benchmarking larger models.

Prioritize reproducible evidence and compatibility with upstream SFINCS, HydroMT-SFINCS and MRRpy. See [known limitations](docs/fork/known-limitations.md).
