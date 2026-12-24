# Technical decisions

## M01 · Track upstream main separately

The initial base was `264e7f7`. The current base is `20eb822`. Keep the Hautacam release as a historical control. Preserve upstream source layout, interfaces, licensing and version strings. Build from an explicit Git revision so a checked-out experiment cannot contaminate its reference.

## D02 · Retain the upstream GPU synchronization

On Hautacam the GPU updated current and maximum cell volumes and cumulative infiltration on the device. The writer could read stale host values, including when Green–Ampt used NetCDF inputs instead of the legacy Curve Number file. [Upstream 74b1333](https://github.com/Deltares/SFINCS/commit/74b133394308e8b21ad60ad043ba09098afcd4c3) refreshes current storage at map output and maximum volume and infiltration at maximum output. Keep this implementation and test all three fields independently of budget closure.

## D07 · Preserve rainfall-limited Green–Ampt

Both targets use the same per-cell calculation. Its flux is subtracted from continuity and accumulated as infiltration. A stale flux on dry steps therefore changes the water balance itself. Positive-conductivity cells still need their dry recovery updates. At zero conductivity the recovery depth and coefficient are zero and the first wet step must bypass the all-rain shortcut. Treat exactly zero as impermeable. Negative conductivity is outside the physical domain and requires a separate input-policy decision.

## Standalone execution

Compile and invoke SFINCS directly. Keep optional installation tools separate from the solver and validation environment. Use small closed basins to isolate numerical behavior from watershed parameter uncertainty.
