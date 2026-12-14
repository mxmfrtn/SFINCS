# Development and upstream synchronization

The initial upstream reference is [264e7f7](https://github.com/Deltares/SFINCS/commit/264e7f7aa07d9af5d67023aede78d467bb6e31e2), 29 commits beyond [v2.5.0 Hautacam](https://github.com/Deltares/SFINCS/releases/tag/v2.5.0_Hautacam_release) (`9491715c`). The development branch retains upstream version strings. Identify an executable by revision, source tree and SHA-256.

## Standalone Linux build

The tested platform is x86-64 Linux with an NVIDIA driver and HPC SDK 26.11 (CUDA 13.4). On Ubuntu 24.04 or a compatible distribution, install the host compiler and utilities first. Run the remaining commands from the fork checkout in Bash. Choose installation, checkout and build paths without spaces.

```sh
sudo apt-get update
sudo apt-get install build-essential git curl ca-certificates bzip2 tar file python3-venv
```

Install the Linux x86-64 HPC SDK 26.11 package using [NVIDIA’s SDK installer](https://developer.nvidia.com/hpc-sdk/downloads). Select the CUDA 13.4 package. Set `SDK` to the version directory of your installation. Verify the host driver can see the intended GPU.

```sh
export SDK=/opt/nvidia/hpc_sdk/Linux_x86_64/26.11
"$SDK/compilers/bin/nvfortran" -V
"$SDK/compilers/bin/nvc" -V
nvidia-smi --query-gpu=index,name,driver_version,compute_cap --format=csv
```

**Tested dependency versions.** The [Linux x86-64 package lock](../../tests/regression/tools-linux-64.lock) pins NetCDF-C 4.10.1, Autoconf 2.72, Automake, Libtool, m4, pkg-config and their dependencies. Install them into a checkout-local prefix with micromamba. The lock contains explicit conda-forge package URLs and checksums. The solver compiles its bundled NetCDF-Fortran against this NetCDF-C library.

```sh
mkdir -p .runtime/bootstrap
curl -fsSL https://micro.mamba.pm/api/micromamba/linux-64/latest -o .runtime/bootstrap/micromamba.tar.bz2
tar -xjf .runtime/bootstrap/micromamba.tar.bz2 -C .runtime/bootstrap bin/micromamba
export TOOLS="$PWD/.runtime/tools"
.runtime/bootstrap/bin/micromamba create -y -r "$PWD/.runtime/mamba" -p "$TOOLS" -f tests/regression/tools-linux-64.lock
"$TOOLS/bin/nc-config" --version
```

**Distribution packages.** To use the distribution’s versions instead, leave `TOOLS` unset and install the development packages below. A clean Ubuntu 24.04 container built both targets with distribution NetCDF-C 4.9.2 and Autoconf 2.71, then passed all eight CPU tests. The GPU device tests used the locked prefix on the host. For either route, each solver build records the resolved libraries in `linked.txt`.

```sh
unset TOOLS
sudo apt-get install autoconf autoconf-archive automake libtool libtool-bin m4 pkg-config libnetcdf-dev
nc-config --version
pkg-config --modversion netcdf
```

**Select hardware and build.** Compute capability 8.6 corresponds to `cc86`. To build for another card, query that card and select a CUDA toolkit included with your SDK and supported by your driver. On a build host without a GPU, set `GPU_TARGET` explicitly for the execution host. The script defaults to `cc86,cuda13.4`. See the [NVIDIA compiler guide](https://docs.nvidia.com/hpc-sdk/compilers/hpc-compilers-user-guide/index.html).

```sh
cap=$(nvidia-smi -i 0 --query-gpu=compute_cap --format=csv,noheader)
export GPU_TARGET="cc${cap/./},cuda13.4"
tests/regression/build.sh HEAD cpu .runtime/dev-cpu
tests/regression/build.sh HEAD gpu .runtime/dev-gpu
```

Each build extracts the named committed revision into a new directory, including the source licence. Keep the SDK and dependency prefix accessible at runtime. Use a fresh output directory for each build. The resulting `sfincs` executable runs in a directory containing `sfincs.inp` and its model files. Python is used only for the [regression runner](validation.md). See the [GPU guide](gpu.md) for direct execution, device verification and optional MRRpy registration.

## Merge upstream changes

Keep `origin` pointing to `mxmfrtn/SFINCS` and `upstream` to `Deltares/SFINCS`. Use a sibling worktree for `main` so tracked upstream files cannot overwrite private files during branch switches. From the development checkout, set `main_worktree` to the absolute path of the sibling worktree. Use `git worktree list` to find an existing checkout. For a new worktree, run `git worktree add "$main_worktree" main` once after setting the path. Before each merge, back up private instructions outside both trees, inspect upstream changes to locally excluded paths and move conflicting local copies aside.

```sh
main_worktree=/absolute/path/to/main-worktree
git remote -v
git fetch upstream
git -C "$main_worktree" merge --ff-only upstream/main
git switch dev
git diff --name-status main...dev
git merge --no-commit --no-ff main
```

Stop on a failed fast-forward. Review upstream fixes against the fork and retire superseded changes with regression evidence. Resolve modify/delete conflicts on private instructions by retaining their deletion from the development index, then restore local copies and verify exclusions with `git check-ignore -v` and `git ls-files`. Inspect `git diff --cached` and `git diff --cached --check` before committing the merge. Rebuild both references and run the [validation matrix](validation.md) before distributing results. No publication is part of synchronization.

Read the upstream [style](../../source/CODING_STYLE.md), [development](../../source/CODING_DEVELOP.md) and [review](../../source/CODING_REVIEW.md) guides. Keep independent solver changes in separate commits with reproducible cases and measured results.
