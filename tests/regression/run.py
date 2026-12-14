"""Run synthetic SFINCS regressions directly from an isolated build directory."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import time
import tomllib

import netCDF4 as nc
import numpy as np

STRUCTURES = Path(__file__).resolve().parent / "structures"
INPUTS = Path(__file__).resolve().parent / "inputs"
# Map start, end, interval and maximum-output interval in seconds. History is 60 s.
CASES = {"steady": (0, 3600, 300, 3600), "dry": (840, 960, 60, 60),
         "sealed": (0, 60, 60, 60), "mixed": (0, 3600, 300, 300),
         "disabled": (0, 3600, 300, 3600)}
VOLUMES = {"subgrid_volume": 2e-5, "zvolmax": 2e-5, "cuminf": 1e-8}
MAP = {"zs": 1e-6, "zsmax": 1e-6, "u": 5e-6, "v": 5e-6, "vmax": 5e-6, "sigma": 1e-6}
HISTORY = {"point_zs": 1e-6, "point_qinf": 1e-5, "crosssection_discharge": 5e-6}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(case, dest):
    dest.mkdir()
    for folder in ("common", "steady" if case == "disabled" else case):
        for path in (INPUTS / folder).iterdir():
            shutil.copyfile(path, dest / path.name)
    if case == "disabled":
        p = dest / "sfincs.inp"
        text = re.sub(r"(?m)^(storecumprcp|storezvolume)\s*=.*$", r"\1 = 0", p.read_text())
        p.write_text(text.rstrip() + "\nstorezvolmax = 0\n")
    return {p.name: digest(p) for p in sorted(dest.iterdir())}


def nvidia(*args):
    return subprocess.check_output(
        ["nvidia-smi", *args, "--format=csv,noheader,nounits"], text=True, timeout=10
    ).strip()


def execute(exe, dest, gpu):
    env = dict(os.environ, OMP_NUM_THREADS="1", OMP_DYNAMIC="FALSE", CUDA_VISIBLE_DEVICES="")
    if gpu:
        env.update(ACC_DEVICE_TYPE="nvidia", NVCOMPILER_ACC_DEVICE_TYPE="nvidia",
                   CUDA_VISIBLE_DEVICES=gpu, NVCOMPILER_ACC_NOTIFY="1")
    console = dest / "console.log"
    hits = 0
    start = time.monotonic()
    with console.open("wb") as out, subprocess.Popen(
        [exe], cwd=dest, env=env, stdout=out, stderr=subprocess.STDOUT
    ) as process:
        try:
            if gpu:
                while process.poll() is None:
                    pids = nvidia("-i", gpu, "--query-compute-apps=pid").splitlines()
                    hits += str(process.pid) in pids
                    if time.monotonic() - start > 120:
                        raise TimeoutError(dest)
                    time.sleep(0.01)
            process.wait(timeout=120)
        finally:
            if process.poll() is None:
                process.kill()
    elapsed = time.monotonic() - start
    require(process.returncode == 0, f"Solver failed in {dest}")
    log = (dest / "sfincs.log").read_text()
    require("Simulation finished" in log and not re.search(r"^\s*error\b", log, re.I | re.M),
            f"Incomplete run in {dest}")
    if not gpu:
        require("Using 1 of " in log, "Expected one OpenMP thread")
    launches = structure_launches = 0
    with console.open("rb") as stream:
        for line in stream:
            if b"launch CUDA kernel" in line:
                launches += 1
                structure_launches += b"sfincs_src_structures" in line
    require(not gpu or (hits and launches), f"Missing live GPU PID or kernel evidence in {dest}")
    return dict(wall_s=elapsed, pid=process.pid, gpu_samples=hits, kernels=launches, structure_kernels=structure_launches)


def compare(dataset, fields, reference, skip=()):
    errors = {}
    for key, tol in fields.items():
        values = dataset[key][:]
        require(np.isfinite(values.compressed()).all(), f"Non-finite {key}")
        if reference is None or key in skip:
            continue
        other = reference[key][:]
        np.testing.assert_array_equal(np.ma.getmaskarray(values), np.ma.getmaskarray(other),
                                      err_msg=f"{key} mask")
        delta = np.abs(values.compressed().astype(float) - other.compressed())
        errors[key] = float(delta.max(initial=0))
        require(errors[key] <= tol, f"{key} difference {errors[key]} exceeds {tol}")
    return errors


def inspect(case, dest, expected, reference=None):
    from contextlib import ExitStack
    start, end, interval, maximum = CASES[case]
    stale = expected == "stale"
    with ExitStack() as stack:
        def read(root, name):
            return stack.enter_context(nc.Dataset(root / name)) if root else None

        grid = read(dest, "sfincs.nc")
        soil = read(dest, "sfincs.infiltration.nc")
        m, h = read(dest, "sfincs_map.nc"), read(dest, "sfincs_his.nc")
        for ds, clock, step in [(m, "time", interval), (m, "timemax", maximum), (h, "time", 60)]:
            first = start + step if clock == "timemax" else start
            np.testing.assert_array_equal(ds[clock][:], np.arange(first, end + 1, step))
            require(np.all(ds["status"][:] == 0), "Nonzero solver status")
        require(len(grid["level"]) == 496 and np.all(grid["mask"][:] == 1), "Unexpected mesh")
        for key in ("mesh2d_face_x", "mesh2d_face_y"):
            np.testing.assert_array_equal(m[key][:], grid[key][:])
        np.testing.assert_array_equal(m["msk"][:], grid["mask"][:])
        fields = dict(MAP)
        if case == "disabled":
            require(not (set(VOLUMES) | {"cumprcp"}) & m.variables.keys(), "Disabled output present")
        else:
            fields.update(VOLUMES, cumprcp=1e-8)
        errors = compare(m, fields, read(reference, "sfincs_map.nc"), VOLUMES if stale else ())
        errors.update(compare(h, HISTORY, read(reference, "sfincs_his.nc")))
        result = dict(max_errors=errors)
        if case == "disabled":
            return result

        area = grid.dx * grid.dy / 4.0 ** (grid["level"][:].data.astype(float) - 1)
        require(area.sum() == 65536, "Unexpected basin area")
        for key in ("cumprcp", "cuminf", "subgrid_volume", "point_qinf"):
            data = (h if key == "point_qinf" else m)[key][:]
            require(data.count() == data.size, f"Missing {key}")
        rain = m["cumprcp"][:].data.astype(float)
        inf = m["cuminf"][:].data.astype(float)
        stored = m["subgrid_volume"][:].data.astype(float)
        peak = m["zvolmax"][:]
        rate = h["point_qinf"][:, 0].data
        water = float(rain[-1] @ area)
        loss = float(inf[-1] @ area)
        change = float((stored[-1] - stored[0]).sum())
        require(water > 0 and np.all(inf >= 0), "Invalid precipitation or infiltration")
        residual = 100 * (water - loss - change) / water
        result.update(rain_m3=water, loss_m3=loss, storage_change_m3=change,
                      residual_pct=residual, min_storage_m3=float(stored.min()))
        if stale:
            require(np.max(rate) > 0 and np.ptp(h["point_zs"][:]) > 0 and
                    not inf.any() and not stored.any() and peak.count() and not peak.compressed().any(),
                    "Expected all three historical stale fields with active hydraulics")
            return result
        require(abs(residual) < 0.1, f"Budget residual {residual}%")
        if case == "steady":
            require(np.all(inf > 0) and np.all(np.diff(stored.sum(axis=1)) > 0)
                    and peak.count() == 496 and np.all(peak[-1] + 2e-5 >= stored.max(axis=0))
                    and np.ptp(h["point_zs"][:]) > 0, "Missing steady-rain response")
        if case in ("dry", "mixed"):
            at = 0 if case == "dry" else 5
            require(np.all(rain[at:] == rain[at]) and np.any(inf[at] > 0), "Invalid dry window")
            result["dry_loss_m3"] = float((inf[-1] - inf[at]) @ area)
            if expected == "upstream":
                require(result["dry_loss_m3"] > 0, "Dry defect did not reproduce")
            else:
                require(np.all(inf[at:] == inf[at]) and rate[-1] == 0, "Dry loss persisted")
                if case == "dry":
                    require(stored.min() >= -1e-8, "Dry forcing created a signed storage deficit")
        if case in ("sealed", "mixed"):
            sealed = soil["ks"][:].data == 0
            require(sealed.sum() == (48 if case == "sealed" else 248), "Wrong soil mask")
            result["sealed_m3"] = float(inf[-1, sealed] @ area[sealed])
            require(np.all(inf[-1, ~sealed] > 0), "No uptake in permeable soil")
            if expected == "fixed":
                require(not inf[:, sealed].any() and not rate.any(), "Impermeable uptake")
                require(np.all(m["sigma"][:, sealed] == soil["sigma"][:][sealed]),
                        "Impermeable cells changed soil deficit")
                if case == "mixed":
                    np.testing.assert_allclose(inf[:, ~sealed], rain[:, ~sealed], atol=1e-8, rtol=0)
            else:
                require(result["sealed_m3"] > 0 and rate[0] > 0, "Sealed defect did not reproduce")
        return result


def prepare_structure(case, dest, manifest):
    dest.mkdir()
    for name in manifest["inputs"]:
        folder = case if name == "connection.toml" else "common"
        shutil.copyfile(STRUCTURES / folder / name, dest / name)
    hashes = {p.name: digest(p) for p in dest.iterdir()}
    require(hashes == manifest["inputs"], f"{case}: historical inputs differ")
    return hashes


def structure_series(dest, connection):
    with nc.Dataset(dest / "sfincs_his.nc") as history, nc.Dataset(dest / "sfincs_map.nc") as maps:
        for data in (history, maps):
            np.testing.assert_array_equal(data["time"][:], np.arange(901))
            np.testing.assert_array_equal(data["status"][:], 0)
        x = maps["mesh2d_face_x"][:]
        y = maps["mesh2d_face_y"][:]
        endpoints = []
        for xx, yy in (connection["src_1"], connection["src_2"]):
            matches = np.flatnonzero((x == xx) & (y == yy))
            require(matches.size == 1, f"Missing or ambiguous connection face at {xx}, {yy}")
            endpoints.append(matches.item())
        stages = maps["zs"][:, endpoints]
        flux = history["drainage_discharge"][:, 0]
        surface = history["crosssection_discharge"][:]
        volumes = maps["subgrid_volume"][:]
        for values in (stages, flux, surface, volumes):
            require(not np.ma.count_masked(values) and np.isfinite(values).all(),
                    f"Missing or non-finite structure data in {dest}")
        require(np.all(surface == 0), "Surface discharge crossed the closed embankment")
        west = x < x[endpoints].mean()
        change = volumes[-1].astype(float) - volumes[0].astype(float)
        storage = np.array([change[west].sum(), change[~west].sum()])
        return flux.data.astype(float), stages.data.astype(float), storage


def discharge_error(q, reference):
    return float(100 * np.abs(q - reference).sum() / np.abs(reference).sum())


def structure_comparison(q, stages, reference, reference_stages):
    error = discharge_error(q, reference)
    peak = 100 * max(abs(q.min() / reference.min() - 1), abs(q.max() / reference.max() - 1))
    stage = np.abs(stages - reference_stages).max()
    require(error <= 5 and peak <= 1 and stage <= 0.01,
            f"Structure comparison failed: discharge {error}%, peak {peak}%, stage {stage} m")
    return dict(discharge_error_pct=error, peak_error_pct=peak, endpoint_error_m=stage)


def connection_rating(connection, stages):
    """Independent discharge for these two full barrels and the simple connection."""
    head = stages[:, 0] - stages[:, 1]
    coef = connection.get("flow_coef", 0.6)
    if connection["type"] == "culvert_simple":
        return coef * np.sign(head) * np.sqrt(np.abs(head))
    if connection.get("shape") == "circular":
        height = connection["diameter"]
        area = np.pi * height**2 / 4
        radius = height / 4
    else:
        height, width = connection["height"], connection["width"]
        area = width * height
        radius = area / (2 * (width + height))
    gravity = 9.81
    depth = stages.max(axis=1) - max(connection["invert_1"], connection["invert_2"])
    require(np.all(depth >= height - 1e-6), "Barrel outside full-flow test regime")
    friction = connection["length"] * connection.get("mannings_n", 0.013)**2 / radius**(4 / 3)
    loss = 1 / coef**2 + 2 * gravity * friction
    outlet = area * np.sqrt(2 * gravity * np.abs(head) / loss)
    inlet = coef * area * np.sqrt(2 * gravity * (depth - height / 2))
    require(np.all(outlet <= inlet), "Barrel outside outlet-control test regime")
    return np.sign(head) * outlet


def inspect_structure(case, dest, manifest, cpu_reference):
    ref_path = STRUCTURES / case / "reference.csv"
    require(digest(ref_path) == manifest["reference_sha256"], f"{case}: reference changed")
    ref = np.genfromtxt(ref_path, names=True, delimiter=",")
    np.testing.assert_array_equal(ref["seconds"], np.arange(901))
    with (dest / "connection.toml").open("rb") as stream:
        connection = tomllib.load(stream)["src_structure"][0]
    q, stages, storage = structure_series(dest, connection)
    require(q.min() < 0 < q.max(), "Connection flow must reverse")
    official = structure_comparison(q, stages, ref["simulated_m3s"],
                                    np.column_stack((ref["west_stage_m"], ref["east_stage_m"])))
    equation_error = discharge_error(q, connection_rating(connection, stages))
    forcing = np.loadtxt(dest / "q.dis")
    supply = np.trapezoid(forcing[:, 1:], forcing[:, 0], axis=0).reshape(2, 4).sum(axis=1)
    np.testing.assert_array_equal(supply, [1440, 2880])
    net = np.trapezoid(q, ref["seconds"])
    residual = 100 * (supply.sum() - storage.sum()) / supply.sum()
    side_error = 100 * np.abs((supply - storage) * [1, -1] - net).max() / supply.sum()
    require(equation_error <= 5 and abs(residual) <= 0.1 and side_error <= 1,
            f"{case}: equation {equation_error}%, balance {residual}%, side {side_error}%")
    result = dict(official_cpu=official, equation_error_pct=equation_error,
                  min_q_m3s=q.min(), max_q_m3s=q.max(), net_transfer_m3=net,
                  storage_gain_m3=storage.sum(), residual_pct=residual, side_error_pct=side_error)
    if cpu_reference:
        cpu_q, cpu_stages, _ = structure_series(cpu_reference / case, connection)
        result["matched_cpu"] = structure_comparison(q, stages, cpu_q, cpu_stages)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("build", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--target", choices=("cpu", "gpu"), required=True)
    p.add_argument("--structures", action="store_true", help="Run three historical connection fixtures")
    p.add_argument("--expect", choices=("fixed", "upstream", "dry-only", "stale"), default="fixed")
    p.add_argument("--cpu-reference", type=Path, help="Matching CPU run directory for GPU checks")
    p.add_argument("--baseline", type=Path, help="Unmodified same-target run for steady controls")
    p.add_argument("--device", default="0", help="NVIDIA index or UUID")
    args = p.parse_args()
    gpu = args.target == "gpu"
    require(not args.structures or (args.expect == "fixed" and not args.baseline),
            "--structures uses the fixed-source checks and its own archived references")
    require(gpu == bool(args.cpu_reference), "Supply --cpu-reference only and always for GPU runs")
    require(args.expect != "stale" or gpu, "Stale-output control needs the Hautacam GPU build")
    exe = (args.build / "sfincs").resolve(strict=True)
    sha = digest(exe)
    require(sha == (args.build / "executable.sha256").read_text().split()[0], "Executable changed")
    links = subprocess.check_output(["ldd", exe], text=True)
    require("not found" not in links and ("libaccdevice.so" in links) == gpu, "Wrong runtime linkage")
    require(gpu or "libnvomp.so" in links, "Expected NVIDIA OpenMP runtime")
    info = dict(target=args.target, expected=args.expect, executable_sha256=sha,
                revision=(args.build / "revision").read_text().strip(),
                source_tree=(args.build / "source-tree").read_text().strip(),
                python=platform.python_version(), numpy=np.__version__, netcdf4=nc.__version__,
                mrrpy_present=importlib.util.find_spec("MRRpy") is not None, cases={})
    args.output.mkdir(parents=True)
    (args.output / "linked.txt").write_text(links)
    device = None
    if gpu:
        cpu = json.loads((args.cpu_reference / "results.json").read_text())
        require(cpu["target"] == "cpu" and cpu["source_tree"] == info["source_tree"],
                "CPU reference must use the same source")
        info["device"] = nvidia("-i", args.device, "--query-gpu=uuid,name,driver_version,memory.total")
        device = info["device"].split(",")[0]
        require(device.startswith("GPU-"), "Could not select an NVIDIA device")
    if args.baseline:
        baseline = json.loads((args.baseline / "results.json").read_text())
        require(baseline["target"] == args.target and baseline["expected"] == "upstream",
                "Expected an unmodified reference on the same target")
    cases = ["steady"] if args.expect == "stale" else CASES
    if args.structures:
        manifests = json.loads((STRUCTURES / "manifest.json").read_text())
        cases = ("ST02", "ST03", "ST04")
    for case in cases:
        dest = args.output / case
        hashes = prepare_structure(case, dest, manifests[case]) if args.structures else prepare(case, dest)
        if gpu:
            require(hashes == cpu["cases"][case]["inputs"], "CPU inputs differ")
        result = execute(exe, dest, device)
        result["inputs"] = hashes
        if args.structures:
            require(not gpu or result["structure_kernels"] > 0, f"{case}: no structure kernel launches")
            result.update(inspect_structure(case, dest, manifests[case], args.cpu_reference))
        else:
            result.update(inspect(case, dest, args.expect, args.cpu_reference / case if gpu else None))
        if args.baseline:
            require(hashes == baseline["cases"][case]["inputs"], "Baseline inputs differ")
            if case in ("steady", "disabled"):
                result["baseline_errors"] = inspect(case, dest, args.expect,
                                                    args.baseline / case)["max_errors"]
        info["cases"][case] = result
        print(case, {k: v for k, v in result.items() if not isinstance(v, dict)}, flush=True)
    (args.output / "results.json").write_text(json.dumps(info, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
