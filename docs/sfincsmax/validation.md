# Validation record

## M01 baseline

A 496-cell, 65,536 m² closed basin uses two quadtree levels, 36 refinement transitions and 12 subgrid levels. The initial CPU controls used NVIDIA HPC SDK 26.11 with one OpenMP thread. Both Hautacam and upstream `264e7f7` removed 1.092253 m³ during a dry minute and 0.006827 m³ over 48 impermeable cells during a separate one-minute storm.

The archived Hautacam GPU steady-rain run reported zero cumulative infiltration and zero current and maximum volume. The archived output-only correction recovered the new CPU control within 0.000012 m³ per cell for storage and exactly for cumulative infiltration. Each archived run recorded 36,010 launches. These historical measurements do not validate the current GPU build.
