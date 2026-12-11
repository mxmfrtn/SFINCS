# Development and upstream synchronization

The initial upstream reference is [264e7f7](https://github.com/Deltares/SFINCS/commit/264e7f7aa07d9af5d67023aede78d467bb6e31e2), 29 commits beyond [v2.5.0 Hautacam](https://github.com/Deltares/SFINCS/releases/tag/v2.5.0_Hautacam_release) (`9491715c`). The development branch retains upstream version strings. Identify an executable by revision, source tree and SHA-256.

## Standalone Linux build

Use Git, Bash, GNU make, GCC development headers, Autoconf, Automake, Libtool, m4, pkg-config, NetCDF-C and the NVIDIA HPC SDK. The solver builds its bundled NetCDF-Fortran. Set `SDK` to the version directory containing `compilers/` and `TOOLS` to the prefix containing `bin/nc-config` and `lib/pkgconfig/netcdf.pc`. Use absolute paths without spaces. Run from the repository root.

```sh
export SDK=/opt/nvidia/hpc_sdk/Linux_x86_64/26.11
export TOOLS=/opt/sfincs-tools
tests/sfincsmax/build.sh HEAD cpu .runtime/dev-cpu
tests/sfincsmax/build.sh HEAD gpu .runtime/dev-gpu
solver="$PWD/.runtime/dev-cpu/sfincs"
(cd /path/to/model && OMP_NUM_THREADS=1 "$solver")
```

Each build extracts the committed source into a new directory. Uncommitted edits are excluded. Use a fresh output path each time. For GPU execution and target selection see the [GPU guide](gpu.md). Neither building nor running requires Python or MRRpy. Python is used for [regression checks](validation.md). Other upstream build options are described in the [original build guide](../../source/README.md).

## Merge upstream changes

Keep `origin` pointing to `mxmfrtn/SFINCSmax` and `upstream` to `Deltares/SFINCS`. Use a sibling worktree for `main` so tracked upstream files cannot overwrite private files during branch switches. From a clean development checkout, create it once with `git worktree add ../SFINCSmax-main main`. Before each merge, back up private instructions outside both trees, inspect upstream changes to locally excluded paths and move conflicting local copies aside.

```sh
git remote -v
git fetch upstream
git -C ../SFINCSmax-main merge --ff-only upstream/main
git switch sfincsmax-dev
git diff --name-status main...sfincsmax-dev
git merge --no-commit --no-ff main
```

Stop on a failed fast-forward. Review upstream fixes against the fork and retire superseded changes with regression evidence. Resolve modify/delete conflicts on private instructions by retaining their deletion from the development index, then restore local copies and verify exclusions with `git check-ignore -v` and `git ls-files`. Inspect `git diff --cached` and `git diff --cached --check` before committing the merge. Rebuild both references and run the [validation matrix](validation.md) before distributing results. No publication is part of synchronization.

Read the upstream [style](../../source/CODING_STYLE.md), [development](../../source/CODING_DEVELOP.md) and [review](../../source/CODING_REVIEW.md) guides. Keep independent solver changes in separate commits with reproducible cases and measured results.
