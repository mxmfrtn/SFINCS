# NVIDIA GPU execution

The fork’s [build script](../../tests/regression/build.sh) compiles a selected Git revision as a standalone OpenACC executable. Follow the [Linux build instructions](development.md) with target `gpu`. The default target is `cc86,cuda13.4` with NVIDIA HPC SDK 26.11. Override `GPU_TARGET` for another supported architecture and toolkit. The script passes OpenACC flags to compilation and linking, disables OpenMP and builds in serial dependency order. Inspect the recorded commands in `build.log`. A successful cross-compilation establishes build compatibility only.

## Run directly

Use a compatible NVIDIA driver and its matching userspace libraries. Check the selected device with `nvidia-smi -L`. A kernel driver and NVML mismatch can prevent device access. Avoid changing system libraries for a test.

```sh
export LD_LIBRARY_PATH="$SDK/compilers/lib:$TOOLS/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export ACC_DEVICE_TYPE=nvidia NVCOMPILER_ACC_DEVICE_TYPE=nvidia
export NVCOMPILER_ACC_NOTIFY=1
solver="$PWD/.runtime/dev-gpu/sfincs"
ldd "$solver"
(cd /path/to/model && "$solver" > console.log 2>&1)
```

For a verified run, use the fork’s [regression runner](../../tests/regression/run.py) with a CPU reference built from the same source. The [validation guide](validation.md) gives the commands and tolerances for checking both Green–Ampt fixes, including the dry interval and the first wet step on sealed cells. It checks OpenACC linkage, selects an NVIDIA device by UUID, records CUDA kernel launches and samples the same solver PID on that device. It also checks normal exit, solver completion and numerical results. The SDK notification library must be available. A short run can evade process sampling. Treat missing evidence as inconclusive and repeat the GPU test.

## Optional MRRpy workflow

The original investigations used [MRRpy 1.1.1](acknowledgements.md). In a separate environment with that package installed, choose **one** of the following workflows. Each command can launch a solver smoke test. Use a new registry per build.

```sh
# Build the original Deltares release, independently of this checkout.
MRRPY_HOME="$PWD/.runtime/mrrpy-release" MRRpy install-sfincs --gpu --version v2.5.0_Hautacam_release

# Register a specific locally built fork executable instead.
MRRPY_HOME="$PWD/.runtime/mrrpy-dev" MRRpy install-sfincs --program "$PWD/.runtime/dev-gpu/sfincs"
```

Use the same `MRRPY_HOME` for subsequent MRRpy calls. Supplied programs can be recorded with an unknown version and generic download terms. Retain the actual source revision, licence and executable digest. Registration alone cannot verify GPU execution.
