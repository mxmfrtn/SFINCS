# Validation record

## M01 results · 10 December 2026

**Standalone CPU execution passed. GPU compilation passed. GPU execution remains unverified on this revision.** All five cases passed on the clean fork build and on three repeat runs. This evidence covers a small synthetic basin only. It does not establish watershed accuracy or portability to other compilers.

The comparison used NVIDIA HPC SDK 26.11, NetCDF-C 4.10.1, bundled NetCDF-Fortran 4.6.1 and Autoconf 2.72. The independent build used a clean Git archive, no MRRpy command or registry and an isolated Python 3.12.3 environment with NumPy 2.5.5 and netCDF4 1.7.5.1.post1. The package lookup for MRRpy returned no module. Both executables linked their expected runtimes without missing libraries. Compiler warnings were also present on the unmodified control.

| CPU diagnostic | Upstream `264e7f7` | Dry fix `0bc9a4f` | Both fixes `a074bb9` |
|---|---:|---:|---:|
| Steady infiltration (m³) | 458.413597 | 458.413597 | 458.413597 |
| Loss during the dry minute (m³) | 1.092253 | 0 | 0 |
| Signed storage at 960 s (m³) | −1.101368 | 0 | 0 |
| Initial sealed station rate (mm/h) | 4 | 4 | 0 |
| Total loss on 48 sealed cells (m³) | 0.006827 | 0.006827 | 0 |
| Mixed basin loss over 248 sealed cells (m³) | 0.009102 | 0.009102 | 0 |
| Mixed basin total infiltration (m³) | 16.390019 | 16.115208 | 16.106106 |
| Disabled cumulative and volume fields | Absent | Absent | Absent |

The dry-only intermediate was tested with a local incremental rebuild. For the final clean build, the steady and disabled cases matched the unmodified CPU control exactly in all compared fields. Under steady rain, 3,932.125980 m³ fell and storage rose by 3,473.736694 m³. The mixed basin received 32.212212 m³ and retained 16.106382 m³. Its absolute residual of 0.000859% was the largest among the four cases with budget output. The soil moisture deficit on sealed cells remained unchanged. No negative storage appeared in these corrected cases.

Median solver-reported simulation times in seconds over three alternating upstream/fork pairs were 0.366/0.360 (steady), 0.011/0.011 (dry), 0.007/0.006 (sealed), 0.146/0.142 (mixed) and 0.360/0.356 (disabled). These short tests cannot establish a speedup.

### Build provenance

The CPU target used `-mp` with `configure --disable-openacc` and one thread. The GPU target used `-acc -gpu=cc86,cuda13.4` at compile and link time with `--disable-openmp`. Both used `-DSIZEOF_PTRDIFF_T=999`, `--disable-shared` and serial make. The [build script](../../tests/regression/build.sh) records the exact command lines. Digests identify these particular binaries, including local runtime paths.

| Revision with matching solver source | Target | Executable SHA-256 |
|---|---|---|
| `9491715c` | CPU | `4489bead69861bed9e67bfa816e34420fb18af749fdc1f1ed6281c305413a5fd` |
| `9491715c` | GPU | `ce2e436a197234b82e1de72e372fef7eb3bbaf8ea28e6d2bac683243264232e6` |
| `264e7f7` | CPU | `4f8cd1d726976bf32962fe9bf95c73bcfe08ee46789d58980a7cd9c53af0ff8c` |
| `264e7f7` | GPU | `cabb54ad2059e1dd20753d0af69c0d52b8a6bfc6ab71ca710baf2ed2747e2b84` |
| `a074bb9` | CPU | `101e3cce9ce3fb85f2efa00d5047452744de5ed7dda56e6e161a1a43db15b59b` |
| `a074bb9` | GPU | `000cc1ad0384aa382ff53cc0f78d2e01bfe3c86db26281e74f4ff53a32106dce` |

The final source tree is `5f7de60146a3bd8e56537c2d5881ab31d2c6d1a7`. The original experimental patch SHA-256 values are `55bea75457c1735ec778a9abbcc3320707e88ca296317e4fc803b46d85d44fa6` (D02) and `783cae00681957e8647634d69cf0798e0a475e2fff98284178d61dfa3aa4e57d` (D07). The [decisions](decisions.md) explain which changes were retained. The combined fork source diff from `git diff 264e7f7 a074bb9 -- source/src/sfincs_infiltration.f90` has SHA-256 `07cefee71e14586207b8ea1e2d01d0591dbad0614f53ebfc9fedf5fc28b22979`.

### Historical controls

A 496-cell, 65,536 m² closed basin uses two quadtree levels, 36 refinement transitions and 12 subgrid levels. The initial CPU controls used NVIDIA HPC SDK 26.11 with one OpenMP thread. Both Hautacam and upstream `264e7f7` removed 1.092253 m³ during a dry minute and 0.006827 m³ over 48 impermeable cells during a separate one-minute storm.

The archived Hautacam GPU steady-rain run reported zero cumulative infiltration and zero current and maximum volume. The archived output-only correction recovered the new CPU control within 0.000012 m³ per cell for storage and exactly for cumulative infiltration. The archived runs used SDK 25.3 and CUDA 12.8. Each recorded 36,010 launches and a matching live process. The original and output-only runs had identical input hashes to the fresh CPU control. These historical measurements do not validate the current GPU build.

## GPU culvert tests on Hautacam

The historical comparison used Deltares v2.5.0 Hautacam (`9491715c`). Three synthetic models tested flow through an embankment with a circular barrel, a rectangular barrel, or a simple bidirectional connection. Each model used the same inputs across builds. Both detailed barrels ran full under outlet control at the sampled stages.

| Hautacam GPU build | Observed result |
|---|---|
| MRRpy-registered build, NVIDIA HPC SDK 25.3 / CUDA 12.8, with GPU output and Green–Ampt patches | All three connection cases exited with a segmentation fault. A separate clean 25.3 build also crashed on the circular case. |
| Unmodified release, SDK 26.11 / CUDA 13.4 | All three connection cases passed with the original Deltares structure code. Discharge and stage responded, but the native storage output stayed stale. The water balance was checked independently from stage changes in the two pools. |
| Separately patched release, SDK 26.11 / CUDA 13.4, with GPU output and Green–Ampt patches | All nine GPU checks passed: the three connections, an open channel, a weir, a thin dam, and three infiltration tests. The native storage output recorded the volume gain. |

For each connection, the discharge comparison used 901 one-second samples from the official Deltares CPU reference. The relative error below is the sum of absolute GPU–CPU discharge differences divided by the sum of absolute CPU discharges, expressed as a percentage. The clean and patched 26.11 builds gave identical discharge histories.

| Connection | GPU discharge range (m³/s) | Relative error against CPU |
|---|---:|---:|
| Circular barrel | −0.99371 to +0.79532 | 0.00000272% |
| Rectangular barrel | −2.37311 to +1.63637 | 0.00006843% |
| Simple bidirectional connection | −0.26253 to +0.23937 | 0.00000208% |

Each connection run on the clean 26.11 build recorded 14,401 structure kernel launches and a live solver process on the GPU. The compiler, CUDA toolkit and runtime libraries changed together. SDK 26.11/CUDA 13.4 is the combination demonstrated on this hardware. Partial-barrel flow, inlet control and GPU execution of the current fork source remain open validation items.

## Reproduce without MRRpy

Use a clean Python 3.12 environment and run from the repository root. The solver runs directly as a subprocess. No installer, registry or model builder is consulted. Set `SDK` and `TOOLS` as in [Development](development.md). Each invocation needs a new output directory.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.5.5 netCDF4==1.7.5.1.post1
python -I -c 'import importlib.util as u; assert u.find_spec("MRRpy") is None'
unset SFINCS_PATH MRRPY_HOME PYTHONPATH
export LD_LIBRARY_PATH="$SDK/compilers/lib:$TOOLS/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
for rev in 9491715c 264e7f7 HEAD; do
    tests/regression/build.sh "$rev" cpu ".runtime/$rev-cpu"
done
runner=tests/regression/run.py
for rev in 9491715c 264e7f7; do
    python -I "$runner" ".runtime/$rev-cpu" ".runtime/run-$rev-cpu" --target cpu --expect upstream
done
python -I "$runner" .runtime/HEAD-cpu .runtime/run-HEAD-cpu --target cpu --baseline .runtime/run-264e7f7-cpu
```

Run this second block only with an available NVIDIA device. Use `--device` to select a different index or UUID. An unsuccessful invocation exits nonzero. A completed reference run with `--expect upstream` or `--expect stale` means the known defects were reproduced.

```sh
for rev in 9491715c 264e7f7 HEAD; do
    tests/regression/build.sh "$rev" gpu ".runtime/$rev-gpu"
done
python -I "$runner" .runtime/9491715c-gpu .runtime/run-9491715c-gpu --target gpu --expect stale --cpu-reference .runtime/run-9491715c-cpu
python -I "$runner" .runtime/264e7f7-gpu .runtime/run-264e7f7-gpu --target gpu --expect upstream --cpu-reference .runtime/run-264e7f7-cpu
python -I "$runner" .runtime/HEAD-gpu .runtime/run-HEAD-gpu --target gpu --cpu-reference .runtime/run-HEAD-cpu --baseline .runtime/run-264e7f7-gpu
```

Inspect `results.json`, solver logs, linkage, build logs and executable checksums. The GPU runner requires matching CPU source and input hashes. The historical GPU control uses only steady rain. For the intermediate dry-only correction, use `--expect dry-only`.

## Cases and acceptance criteria

[Input files](../../tests/regression/inputs) come from synthetic HydroMT-SFINCS 2.0.0 closed-basin experiments. Their SHA-256 values were checked against the original input manifests. Shared geometry and default station files are stored once. The sealed case supplies its own stations. No observed watershed data or output files are required.

| Case | Check |
|---|---|
| Steady | One hour of spatially varying rain, increasing signed storage, positive loss, nonzero stage response and valid interval maxima |
| Dry | From 840 to 960 s, require zero additional loss between 900 and 960 s at every face |
| Sealed | Under 4 mm/h, require zero initial station rate and zero cumulative loss on all 48 zero-conductivity cells |
| Mixed | Check 248 sealed cells and 248 permeable cells through a rain pulse and recession |
| Disabled | Repeat steady forcing with cumulative and volume output disabled and check field absence |

Integrate depths using each face area in double precision. Check absolute rain minus infiltration minus signed storage change below 0.1% of rain for the initially dry closed basin. Assess physical invariants separately. A dry cell can have negative volume even when the budget closes.

The tolerances were set from the unmodified CPU controls and archived GPU fields before testing the fork. The largest observed corrected volume discrepancy was 1.14 × 10⁻⁵ m³, stage 4.77 × 10⁻⁷ m and velocity 2.95 × 10⁻⁶ m/s. Fixed absolute comparison limits are 2 × 10⁻⁵ m³ for cell volume, 10⁻⁶ m for stage, 5 × 10⁻⁶ m/s for velocity, 5 × 10⁻⁶ m³/s for discharge, 10⁻⁵ mm/h for point infiltration, 10⁻⁸ m for cumulative depths and 10⁻⁶ for soil deficit. Clocks and masks must match exactly. These limits apply to these fixtures only.
