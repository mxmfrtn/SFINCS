# NVIDIA GPU execution

The fork’s [build script](../../tests/regression/build.sh) compiles a selected Git revision as a standalone OpenACC executable. Follow the [Linux build instructions](development.md) with target `gpu`. The default target is `cc86,cuda13.4` with NVIDIA HPC SDK 26.11. Override `GPU_TARGET` for another supported architecture and toolkit. The script passes OpenACC flags to compilation and linking, disables OpenMP and builds in serial dependency order. Inspect the recorded commands in `build.log`. A successful cross-compilation establishes build compatibility only.

## Run directly

Run from the repository root after the build. Set `model` to an existing SFINCS input directory. GPU index 0 is used here. Querying its UUID selects the same device for the solver and the process check.

```sh
model=/path/to/model
solver="$PWD/.runtime/dev-gpu/sfincs"
export LD_LIBRARY_PATH="$SDK/compilers/lib${TOOLS:+:$TOOLS/lib}${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export CUDA_VISIBLE_DEVICES=$(nvidia-smi -i 0 --query-gpu=uuid --format=csv,noheader)
export ACC_DEVICE_TYPE=nvidia NVCOMPILER_ACC_DEVICE_TYPE=nvidia NVCOMPILER_ACC_NOTIFY=1
ldd "$solver"
(cd "$model" && exec "$solver" > console.log 2>&1) &
solver_pid=$!
while kill -0 "$solver_pid" 2>/dev/null; do
    nvidia-smi -i "$CUDA_VISIBLE_DEVICES" --query-compute-apps=pid --format=csv,noheader | grep -Fx "$solver_pid"
    sleep 0.1
done
wait "$solver_pid" && grep -F 'Simulation finished' "$model/sfincs.log"
grep -m1 'launch CUDA kernel' "$model/console.log"
```

Look for `libaccdevice` with all libraries resolved, the solver PID appearing on the chosen GPU, at least one launch and a successful exit. The notification trace can be large on long runs. For short tests use the automated checks below. A driver/NVML mismatch can prevent device access.

For a verified run, use the fork’s [regression runner](../../tests/regression/run.py) with a CPU reference built from the same source. The [validation guide](validation.md) gives the commands and tolerances for checking both Green–Ampt fixes, including the dry interval and the first wet step on sealed cells. It checks OpenACC linkage, selects an NVIDIA device by UUID, records CUDA kernel launches and samples the same solver PID on that device. It also checks normal exit, solver completion and numerical results. The SDK notification library must be available. A short run can evade process sampling. Treat missing evidence as inconclusive and repeat the GPU test.

## Comparison with the MRRpy 1.1.1 Linux GPU installer

The comparison uses the [tagged installer](https://github.com/SauravBhattarai19/MRRpy/blob/v1.1.1/MRRpy/core/inundation/sfincs_install.py) and this fork’s [build script](../../tests/regression/build.sh). MRRpy provided the starting point for this workflow.

| Build choice | MRRpy 1.1.1 GPU installer | Fork procedure |
|---|---|---|
| Source and SDK | Downloads the selected Deltares release. Discovers the installed `nvfortran` via `PATH` or `NVHPC`. The older registered executable in the culvert experiment used SDK 25.3/CUDA 12.8. The installer does not pin that pair. | Builds a selected Git revision. `SDK` selects the compiler. Validated with SDK 26.11/CUDA 13.4. |
| GPU target | Reads the first reported compute capability from `nvidia-smi`. Passes `-acc -gpu=ccNN` at compile and link time. The compiler selects CUDA. | Passes `-acc -gpu=cc86,cuda13.4` at compile and link time by default. `GPU_TARGET` can select another device/toolkit combination. |
| Optimization and make | Fortran `-fast -O3`, C `-O2`. Parallel make (up to 16 jobs by default), serial retry after failure, then install. Clears `sfincs_LDFLAGS` on GPU make invocations. | Compiler/configure optimization defaults. Serial `make -j1` with the project’s `sfincs_LDFLAGS = -static` libtool rule, then copies the executable. |
| Libraries | Disables OpenMP and shared builds, uses NetCDF-C from the GPU build environment and bundled NetCDF-Fortran. Adds an NVIDIA compiler-library rpath. The automatic conda compiler/tool fallback is for CPU builds. | Also disables OpenMP and shared builds and uses the bundled NetCDF-Fortran. Can pin NetCDF-C and Autotools with `TOOLS`. Adds the compiler and custom NetCDF library paths at link time and inspects dynamic linkage. Both executables still require shared runtime libraries. |
| Acceptance | Runs a small flooded-square smoke test and records the executable in the MRRpy registry. | Writes the source revision, tree, checksum and linkage. The separate regression runner checks GPU PID, kernels, completion and hydraulic results against CPU references. |

Making the CUDA target configurable and running the three small connection cases would let installer developers evaluate a candidate build against the same inputs. The archived comparison changed the compiler, toolkit and runtime libraries together. It establishes a working combination on the tested card. It does not isolate an optimization, build-order or compiler defect.

## Optional MRRpy workflow

The original investigations used [MRRpy 1.1.1](acknowledgements.md). In a separate environment with that package installed, choose **one** of the following workflows. Each command can launch a solver smoke test. Use a new registry per build.

```sh
# Build the original Deltares release with the chosen GPU compiler and host tools.
export PATH="$SDK/compilers/bin${TOOLS:+:$TOOLS/bin}:$PATH"
if [ -n "${TOOLS:-}" ]; then
    export PKG_CONFIG_PATH="$TOOLS/lib/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
    export CPPFLAGS="-I$TOOLS/include"
    export LIBRARY_PATH="$TOOLS/lib${LIBRARY_PATH:+:$LIBRARY_PATH}"
fi
MRRPY_HOME="$PWD/.runtime/mrrpy-release" MRRpy install-sfincs --gpu --version v2.5.0_Hautacam_release

# Register a specific locally built fork executable instead.
MRRPY_HOME="$PWD/.runtime/mrrpy-dev" MRRpy install-sfincs --program "$PWD/.runtime/dev-gpu/sfincs"
```

Use the same `MRRPY_HOME` for subsequent MRRpy calls. Supplied programs can be recorded with an unknown version and generic download terms. Retain the actual source revision, licence and executable digest. Registration alone cannot verify GPU execution.
