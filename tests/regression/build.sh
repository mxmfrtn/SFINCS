#!/usr/bin/env bash
# Build flags adapted from MRRpy 1.1.1, Copyright (c) 2026 Saurav Bhattarai.
# MIT licence and provenance in docs/fork/acknowledgements.md.
# Build from a Git revision, leaving the checkout and other builds untouched.
set -euo pipefail
SDK=$(realpath -e "${SDK:?set SDK to the NVIDIA HPC SDK version directory}")
[[ -x "$SDK/compilers/bin/nvfortran" && -x "$SDK/compilers/bin/nvc" ]] || {
    echo "SDK must contain compilers/bin/nvfortran and nvc" >&2
    exit 2
}
revision=$(git rev-parse --verify "${1:?revision}^{commit}")
case "${2:?cpu or gpu}" in
    cpu) flags=-mp; disable=--disable-openacc ;;
    gpu) flags="-acc -gpu=${GPU_TARGET:-cc86,cuda13.4}"; disable=--disable-openmp ;;
    *) echo "Expected cpu or gpu" >&2; exit 2 ;;
esac
export PATH="$SDK/compilers/bin:$PATH"
export LD_LIBRARY_PATH="$SDK/compilers/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export LDFLAGS="$flags -Wl,-rpath,$SDK/compilers/lib"
if [[ -n "${TOOLS:-}" ]]; then
    TOOLS=$(realpath -e "$TOOLS")
    export PATH="$SDK/compilers/bin:$TOOLS/bin:$PATH"
    export PKG_CONFIG_PATH="$TOOLS/lib/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
    export LD_LIBRARY_PATH="$SDK/compilers/lib:$TOOLS/lib:$LD_LIBRARY_PATH"
    export CPPFLAGS="-I$TOOLS/include"
    export LDFLAGS="$flags -L$TOOLS/lib -Wl,-rpath,$TOOLS/lib -Wl,-rpath,$SDK/compilers/lib"
fi
for tool in autoreconf automake libtoolize pkg-config nc-config make; do
    command -v "$tool" >/dev/null || { echo "Missing build tool: $tool" >&2; exit 2; }
done
pkg-config --atleast-version=4 netcdf || { echo "NetCDF-C development files required" >&2; exit 2; }

out=$(realpath -m "${3:?new build directory}")
mkdir -p "$(dirname "$out")"
mkdir "$out"
exec > >(tee "$out/build.log") 2>&1
git archive "$revision" source LICENSE | tar -x -C "$out"
echo "$revision" > "$out/revision"
git rev-parse "$revision:source" > "$out/source-tree"
cd "$out/source"
nvfortran -V
nvc -V
nc-config --version
autoreconf --version
set -x
autoreconf -vif
./configure FC=nvfortran CC=nvc "FCFLAGS=$flags -DSIZEOF_PTRDIFF_T=999" \
    "$disable" --disable-shared --prefix="$out/install"
make -j1
cp src/sfincs "$out/sfincs"
cd "$out"
sha256sum sfincs > executable.sha256
ldd sfincs | tee linked.txt
if grep -q 'not found' linked.txt; then exit 1; fi
if [[ "$2" == gpu ]]; then
    grep -q libaccdevice linked.txt
else
    grep -q libnvomp linked.txt
    if grep -q libaccdevice linked.txt; then exit 1; fi
fi
