# Validation record

## Spatial forcing · 24 December 2026

The standalone Linux builds of source tree `fa1e96121edd66c3e71939258097b8d6f3cd9a93` passed all 52 cases per target. The 14 existing cases and 21 new simulations ran on one CPU thread and on OpenACC with matching input hashes. The other 17 cases required startup rejection through **both** the executable and the C BMI caller. Each caller printed a marker after receiving the error. Rejections do not count as device execution.

| Build | Standalone executable SHA-256 |
|---|---|
| CPU | `90d821c3209aca33a8a95279f0f50451cfd29f42257ecf955ede2f47d8faf0b6` |
| GPU | `122cc60b8732d033950bafa74c9f9876e96a5e23760ddc1dff272bd1d29c34de` |

Both builds used the same Git tree archive and the toolchain listed for the upstream merge below, without MRRpy. All 35 successful GPU runs had device linkage, 5–98 matching live PID samples and 63–86,406 CUDA kernel launches per run, plus normal completion. These tests use generated inputs. They do not establish accuracy for a particular watershed.

### Changes from fork revision `951f172`

- **Rain placement.** A constant two-row grid previously produced zero rain. Both targets now recover 36 mm/h at all covered centres including the four corners. For steady rain, interpolate between 48 mm/h at x = 700,112 m and 72 mm/h at x = 700,128 m. The central column at x = 700,120 m changed from 47.99895 to 60.00085 mm after one hour. The maximum absolute error over 496 faces was 0.00245 mm against a 0.01 mm limit.
- **Volume and storage.** The one-hour basin total changed from 3,932.126 to 3,981.282 m³ against 3,981.312 m³ expected (0.01% limit). Infiltration was 458.468 m³, signed storage gain was 3,522.834 m³ and the residual was −0.00051% on each target. Minimum recorded storage was zero in the four cases reporting volume. The dry interval and sealed cells had zero additional uptake.
- **Controls.** Steady and disabled share the corrected rain. Their common stage, velocity and soil fields matched exactly on each target. For the other 12 original cases, 405 numeric map and history variables per target matched the archived fork exactly, including masks and clocks, excluding runtime metrics. The original CPU/GPU limits below still apply.
- **Coverage.** Cropping the last rain sample to x = 700,240 m excluded 16 dry active cells covering 4,096 m². The explicit override left their rectangular rain at zero. Moving the final sample to x = 700,248 m covered all 16. A separate geographic test checked the physical area of eight uncovered cells. Tests at y = 5,100,075 m placed the sample edge 0.5 m inside and outside that row.
- **Weather and GPU output.** Gradient, reversed-row, wet-pixel and ASCII checks used analytical fields. Limits were 0.001 mm/h, 0.0001 m/s per wind component and 0.1 Pa. At (55, 35) the wind changed from (2.45, 4.25) to (2.55, 4.35) m/s and pressure from 100,095 to 100,125 Pa. GPU rain without cumulative output changed from zero to 36 mm/h. At 60 s between maximum outputs, cumulative station rain changed from zero to 0.6 mm.
- **River delivery.** A source 1 m north of the grid previously delivered 120 m³ on the southern edge. A distant source reported 120 m³ and delivered none. Both now fail by default. The valid two-minute control delivered 120.00001 m³. Two sources sharing one cell and a third in a separate pool delivered 120.00001 and 240.00007 m³ to their respective pools (0.01 m³ limit). An explicitly skipped NetCDF source retained its prescribed history and added zero. Scalar and bulk BMI lookups agreed on regular, rotated and refined grids, including all 496 refined mesh centres with and without subgrid tables.
- **Independent overrides.** With both faults present, only enabling both settings allowed simulation. The valid source contributed 120 m³ within 0.01 m³ after accounting for rain. The [forcing guide](../input_forcing.rst) describes migration and prescribed history.

Before the final import cleanup, four alternating pairs of steady runs gave median solver simulation times of 0.3680 s before and 0.3625 s after on CPU and 0.5780 s for both on GPU. These short runs include device logging on GPU. They cannot establish a performance change on production grids.

## Upstream merge before spatial corrections · 24 December 2026

All 14 cases passed on both targets for the fork's `source` tree `aa65a8c92fe7d5852b15d36e0727caba81a83cfa`. It differs from [Deltares 20eb822](https://github.com/Deltares/SFINCS/commit/20eb82220dbfaac44cbb1c112940d0a6f35fd953) only in the two Green–Ampt corrections. The [build instructions](development.md) and locked Linux dependencies were used for the previous fork, unmodified upstream and merged source. The merged build used a Git tree archive before commit. All used NVIDIA HPC SDK 26.11, CUDA 13.4, NetCDF-C 4.10.1 and the bundled NetCDF-Fortran. The runner used Python 3.12.3, NumPy 2.5.5 and netCDF4 1.7.5.1.post1 without MRRpy.

| Target | Standalone executable SHA-256 |
|---|---|
| CPU, one OpenMP thread | `903e6bf432ff9d61b1a8b4dfb32d9205bfa3162c07999005523448326a2f6653` |
| GPU, OpenACC | `f90ef88f16f330af77792dce3562cc0a3dd5b5317773bc157cd4c8c757504751` |

**Existing cases.** For each target, 295 numeric map and history variables across the original eight cases matched `6d74e41` exactly, including their masks. The comparison excluded run times, average step and the input metadata variable. Deltares `20eb822` still lost 1.092253 m³ during the dry minute and 0.006827 m³ in the sealed-cell test. Both losses were zero in the fork. The largest rainfall budget residual was 0.000859%. All three connections passed the original discharge, stage and volume limits. Their maximum GPU versus CPU endpoint-stage difference was 2.39 × 10⁻⁷ m.

**New cases.** On each target the six cases matched unmodified `20eb822` across 162 numeric map and history variables. The synthetic regular grid uses local coordinates with one dry corner. The generated inputs have no EPSG identifier.

| Check | Result on both targets |
|---|---|
| ASCII discharge and two NetCDF clocks | A 120 s triangular flow series sampled every 10 s was encoded as fractional minutes since the 2026 model start and since 1970. Relative to ASCII, maximum station-stage errors on `6d74e41` were 0.034598 m and 0.013977 m respectively. Both stage and discharge matched ASCII exactly after the update. |
| Wave statistics | With a 5 s filter, output began at 10 s in 95 wet cells. The dry corner retained fill values. Station and map Hm0 agreed exactly. The maximum error against a double-precision reconstruction from quarter-second map levels was 7.95 × 10⁻⁸ m. |
| BMI on regular and refined subgrid models | The [C caller](../../tests/regression/bmi.c) checked guarded shape buffers, both grid indices, an unknown variable, an unallocated array and explicit `dzbext` allocation. A uniform 0.125 m lift after 2 s with `movingbed_filter = 0` changed bed and stage together. Storage drift was zero in both grids. |

All 14 GPU runs had the expected linkage, 6–122 live process samples per case, CUDA kernel launches and normal completion. The wave case launched 1,443 wave-statistics kernels. Each connection launched 14,401 structure kernels. All GPU comparisons used matching CPU source and input hashes.

**Timing.** Four alternating pairs of steady-rain runs gave median simulation times of 0.5775 s before and 0.6165 s after the merge on CPU, and 0.5530 s and 0.5535 s on GPU. CPU ranges overlapped (0.525–0.680 s and 0.579–0.782 s). These short runs with device logging offer limited evidence about performance on larger domains.

## Earlier CPU and GPU results · 14 December 2026

All eight cases passed on both targets for solver source tree `5f7de60146a3bd8e56537c2d5881ab31d2c6d1a7`, preserved at fork revision `72fdcd814ac3271be6f30f134e1c1a565ba5c920`. Both executables were built from a Git archive using the locked Linux x86-64 dependencies. The standalone test environment used Python 3.12.3, NumPy 2.5.5 and netCDF4 1.7.5.1.post1 with no MRRpy package installed.

| Build detail | Value |
|---|---|
| Compilers and libraries | NVIDIA HPC SDK 26.11-0 (`nvc`, `nvfortran`), CUDA 13.4, NetCDF-C 4.10.1, bundled NetCDF-Fortran, Autoconf 2.72 |
| CPU | `-mp`, `--disable-openacc`, one OpenMP thread. SHA-256 `3287c6d5ddb5b5d33b58cffe340aef61e5de3e3dfcbd44acf943e2e2c345b12c` |
| GPU | `-acc -gpu=cc86,cuda13.4` during compile and link, `--disable-openmp`. SHA-256 `3cd96928a1b6d108c3307043b7802af6fb963f75c84fe309658b88b16ebb972b` |
| Both targets | `-DSIZEOF_PTRDIFF_T=999`, `--disable-shared`, serial make. Runtime search paths include the SDK and NetCDF prefix, so checksums identify these particular builds. |

**Green–Ampt and GPU output.** Steady, dry, sealed, mixed and output-disabled cases passed. Under steady rain the GPU reported 458.413597 m³ of infiltration and a 3,473.736705 m³ storage gain. Across the five tests the largest CPU/GPU differences were 1.15 × 10⁻⁵ m³ in current cell volume, 7.63 × 10⁻⁶ m³ in maximum cell volume, and zero for cumulative infiltration. Both targets gave zero additional dry-minute and sealed-cell loss. The maximum absolute water-balance residual was 0.000859% of rainfall. The disabled case omitted the requested output fields. All five GPU runs completed with 1,089–32,409 CUDA launches per case and live samples of the solver PID.

Replaying the unmodified Hautacam GPU control reproduced the stale output: steady rain and a stage response with zero reported infiltration and storage gain. The Deltares `264e7f7` control refreshed those outputs but reproduced the two infiltration failures. The fork passed the same-target steady and disabled comparisons with that upstream control.

**Connections.** Each row compares all 901 signed discharges with the matching fork CPU run, the official Hautacam CPU record, and the independent rating equation evaluated at the current GPU endpoint stages. The two barrels remained full and outlet-controlled. Both directions carried flow, and surface discharge through the embankment stayed zero.

| Case | GPU range (m³/s) | Error vs fork CPU | Error vs Hautacam CPU | Error vs equation | Global residual | Max side error |
|---|---:|---:|---:|---:|---:|---:|
| Circular | −0.99376 to +0.79515 | 0.00000228% | 0.03856% | 0.04378% | +0.00000649% | 0.000301% |
| Rectangular | −2.37207 to +1.63651 | 0.00001667% | 0.04728% | 0.08043% | +0.00000640% | 0.007116% |
| Simple | −0.26243 to +0.23939 | 0.00000123% | 0.03931% | 0.03483% | +0.00000490% | 0.000345% |

For each case the GPU reported 86,406 kernel launches, including 14,401 from the structure module. The device monitor sampled the matching solver PID 118, 120 and 113 times respectively. GPU/CPU endpoint stages differed by at most 2.39 × 10⁻⁷ m. A separate MRRpy 1.1.1 smoke test registered this GPU executable in a new registry.

A separate checkout containing only the public files reproduced all eight CPU and GPU passes with the documented Python packages in a fresh environment. A clean Ubuntu 24.04 container also built both targets using distribution NetCDF-C 4.9.2 and Autoconf 2.71, then ran all eight cases on CPU. GPU device results above use the locked host build.

## Run the 52 cases

Start in the checkout with the CPU and GPU executables produced by the [build instructions](development.md). Use fresh output directories. The Python environment below is for the test runner. SFINCS itself runs directly.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.5.5 netCDF4==1.7.5.1.post1
export LD_LIBRARY_PATH="$SDK/compilers/lib${TOOLS:+:$TOOLS/lib}${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
runner=tests/regression/run.py
python -I "$runner" .runtime/dev-cpu .runtime/soil-cpu --target cpu
python -I "$runner" .runtime/dev-gpu .runtime/soil-gpu --target gpu --cpu-reference .runtime/soil-cpu
python -I "$runner" .runtime/dev-cpu .runtime/connections-cpu --target cpu --structures
python -I "$runner" .runtime/dev-gpu .runtime/connections-gpu --target gpu --structures --cpu-reference .runtime/connections-cpu
python -I "$runner" .runtime/dev-cpu .runtime/interfaces-cpu --target cpu --interfaces
python -I "$runner" .runtime/dev-gpu .runtime/interfaces-gpu --target gpu --interfaces --cpu-reference .runtime/interfaces-cpu
python -I "$runner" .runtime/dev-cpu .runtime/spatial-cpu --target cpu --spatial
python -I "$runner" .runtime/dev-gpu .runtime/spatial-gpu --target gpu --spatial --cpu-reference .runtime/spatial-cpu
```

Keep the complete build directories and the same exported `SDK`, `GPU_TARGET` and optional `TOOLS` settings. The interface and spatial suites link the C caller against each build's static SFINCS and NetCDF-Fortran libraries. Each BMI case runs in its own process. The forcing and wave cases use the standalone executable.

A successful suite writes `results.json` in its output directory with the revision, source tree, binary and input hashes, case metrics and device evidence. Each case directory contains its model inputs, logs and NetCDF outputs. Use `--device` with an NVIDIA index or UUID on multi-GPU hosts. The runner rejects mismatched CPU inputs or source and exits nonzero on failure. Keep the raw files private because they include local paths and device identifiers.

### Culvert fixture provenance and acceptance

The three [connection fixtures](../../tests/regression/structures) use two level pools separated by a closed embankment, a synthetic refined mesh, subgrid storage and prescribed inflows. Six input files are shared. Each case supplies its own native Deltares connection TOML. The [manifest](../../tests/regression/structures/manifest.json) records all seven input hashes per case. These matched the official CPU, clean GPU and patched GPU historical run manifests before inclusion. The cases use generated geometry, with no watershed data, model builder or external downloads at test time.

The CSVs are one-second histories from the single-threaded official `deltares/sfincs-cpu:sfincs-v2.5.0-Hautacam` image, digest `sha256:ad4f57175b317ec51b8fe6bc3af5079f958c206ffe1308fbce5bc7e8abc479f3`. Their clocks, two endpoint stages and signed discharges were checked against the archived NetCDF files. Each CSV also includes equation discharge and storage on each side. Input coordinates and pool geometry are synthetic. The SHA-256 checks retain byte-level provenance across runs.

For each CPU and GPU run, the runner checks the full 0–900 s clocks, status flags, bidirectional flow and zero surface leakage. Discharge error is 100 × Σ|Q − Qref| / Σ|Qref|, limited to 5% against both the official CPU series and the independent equation. For the simple connection the equation is the signed square root of the head difference times its coefficient. For the full barrels it uses the barrel area, hydraulic radius, length, Manning friction and entrance coefficient at the two endpoint stages. Both signed peak errors must be ≤1% and the maximum endpoint-stage difference ≤0.01 m against the CPU reference. GPU runs repeat the discharge, peak and stage comparisons with the matching fork CPU run and require structure kernel launches.

The west and east inflows integrate to 1,440 and 2,880 m³. The global residual compares total inflow with the change in native signed cell volumes. Each side’s budget also includes the integrated signed connection discharge. The limits are 0.1% globally and 1% per side, normalized by total inflow. The tests cover the specified geometry and regimes.

## Earlier CPU controls · 10 December 2026

The 10 December investigation completed CPU runtime checks and GPU compilation. All five cases passed on the clean fork build and on three repeat runs. This evidence covers a small synthetic basin only. It does not establish watershed accuracy or portability to other compilers.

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

The dry-step and combined-fix build records identify the same solver trees as public commits `0bc9a4f` and `a074bb9`, respectively. The final source tree is `5f7de60146a3bd8e56537c2d5881ab31d2c6d1a7`. The original experimental patch SHA-256 values are `55bea75457c1735ec778a9abbcc3320707e88ca296317e4fc803b46d85d44fa6` (D02) and `783cae00681957e8647634d69cf0798e0a475e2fff98284178d61dfa3aa4e57d` (D07). The [decisions](decisions.md) explain which changes were retained. The combined fork source diff from `git diff 264e7f7 a074bb9 -- source/src/sfincs_infiltration.f90` has SHA-256 `07cefee71e14586207b8ea1e2d01d0591dbad0614f53ebfc9fedf5fc28b22979`.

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

Each connection run on the clean 26.11 build recorded 14,401 structure kernel launches and a live solver process on the GPU. The compiler, CUDA toolkit and runtime libraries changed together. SDK 26.11/CUDA 13.4 passed these three connection cases. Partial-barrel flow and inlet control remain open validation items.

## Optional historical infiltration controls

The historical `--baseline` comparison expects the earlier NetCDF sample offset. Use `951f172` with the original unmodified forcing files for that comparison. For a different historical model use its original binary and inputs, including any manual coordinate adjustment. Run the current solver with the independent targets above.

Use a clean Python 3.12 environment and run from the repository root. The solver runs directly as a subprocess. No installer, registry or model builder is consulted. Set `SDK` and `TOOLS` as in [Development](development.md). Each invocation needs a new output directory.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install numpy==2.5.5 netCDF4==1.7.5.1.post1
python -I -c 'import importlib.util as u; assert u.find_spec("MRRpy") is None'
unset SFINCS_PATH MRRPY_HOME PYTHONPATH
export LD_LIBRARY_PATH="$SDK/compilers/lib${TOOLS:+:$TOOLS/lib}${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
for rev in 9491715c 264e7f7 951f172; do
    tests/regression/build.sh "$rev" cpu ".runtime/$rev-cpu"
done
runner=tests/regression/run.py
for rev in 9491715c 264e7f7; do
    python -I "$runner" ".runtime/$rev-cpu" ".runtime/run-$rev-cpu" --target cpu --expect upstream
done
python -I "$runner" .runtime/951f172-cpu .runtime/run-951f172-cpu --target cpu --baseline .runtime/run-264e7f7-cpu
```

Run this second block only with an available NVIDIA device. Use `--device` to select a different index or UUID. An unsuccessful invocation exits nonzero. A completed reference run with `--expect upstream` or `--expect stale` means the known defects were reproduced.

```sh
for rev in 9491715c 264e7f7 951f172; do
    tests/regression/build.sh "$rev" gpu ".runtime/$rev-gpu"
done
python -I "$runner" .runtime/9491715c-gpu .runtime/run-9491715c-gpu --target gpu --expect stale --cpu-reference .runtime/run-9491715c-cpu
python -I "$runner" .runtime/264e7f7-gpu .runtime/run-264e7f7-gpu --target gpu --expect upstream --cpu-reference .runtime/run-264e7f7-cpu
python -I "$runner" .runtime/951f172-gpu .runtime/run-951f172-gpu --target gpu --cpu-reference .runtime/run-951f172-cpu --baseline .runtime/run-264e7f7-gpu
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
