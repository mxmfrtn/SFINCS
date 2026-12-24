"""Generated spatial forcing cases. Coordinates and expected fields come from the input geometry."""
import os
import re
import subprocess

import netCDF4 as nc
import numpy as np

if not __debug__:
    raise RuntimeError("Spatial checks require Python assertions")

RAIN = "No rectangular rain at "
RIVER = "Skipping river source "
BAD_AXES = {"short": ("ampr x", [5]), "duplicate": ("amuv x", [5, 5]),
            "irregular": ("amp x", [5, 55, 115]), "nonfinite": ("ampr x", [5, np.nan, 115])}
REJECT = {case: [f"Invalid {axis} axis"] for case, (axis, _) in BAD_AXES.items()}
REJECT.update(crop=[RAIN + "16"], geographic=[RAIN + "8"], edge_out=[RAIN + "12"],
               west=[RIVER], north=[RIVER], masked=[RIVER],
              boundary=[RIVER, "kcs=2"], remote=[RIVER], netcdf_miss=[RIVER],
              **{f"both_{flags}": [RAIN + "8", RIVER] for flags in ("00", "01", "10", "default")})
WEATHER = ("two", "gradient", "reversed", "ascii_grid", "pixel", "projected",
           "wind", "pressure", "instant", "all", "edge_in", "strict")
CASES = (*REJECT, *WEATHER, "crop_allowed", "endpoint", "both_11", "skipped", "pools",
         "regular", "rotated", "refined", "subgrid")


def grid(path, x, y, fields, year=2026, dtype="f8"):
    with nc.Dataset(path, "w", format="NETCDF3_CLASSIC") as data:
        for name, values in (("time", [0, 60 if year == 2000 else 2]), ("x", x), ("y", y)):
            data.createDimension(name, len(values))
            data.createVariable(name, "f8" if name == "time" else dtype, (name,))[:] = values
        data["time"].units = f"minutes since {year}-01-01 00:00:00"
        for name, values in fields.items():
            data.createVariable(name, "f4", ("time", "y", "x"))[:] = values


def weather(case, dest):
    x, y = np.array([5, 60, 115]), np.array([5, 40, 75])
    cfg = dict(storemeteo=1, dtwnd=60, tspinup=0, dtmaxout=120, storecumprcp=int(case != "instant"))
    kind = "ampr"
    if case in BAD_AXES:
        label, x = BAD_AXES[case]
        kind = label.split()[0]
        cfg.update(allow_partial_rain=1, allow_invalid_river_sources=1)
    elif case == "two":
        x, y = [5, 115], [5, 75]
    elif case == "reversed":
        y = y[::-1]
    elif case == "wind":
        kind = "amuv"
    elif case == "pressure":
        kind = "amp"
    elif case.startswith("both_"):
        x = [5, 105]
    elif case == "geographic":
        cfg.update(x0=0, y0=45, crsgeo=1)
        x, y = [0, 0.011], [45, 45.01]
        inp = dest / "sfincs.inp"
        inp.write_text(re.sub(r"(?m)^([d][xy]) = 10$", r"\1 = 0.001", inp.read_text()))
        (dest / "q.src").write_text("0.0055 45.0035\n")
        (dest / "sfincs.obs").write_text('0.0055 45.0035 "pool"\n')
    elif case == "strict":
        cfg.update(allow_partial_rain=0, allow_invalid_river_sources=0, storecumprcp=0)
    elif case in ("projected", "edge_in", "edge_out"):
        cfg.update(x0=700000, y0=5100000)
        x = 700000 + np.arange(9) * 15.3
        y = 5100000 + np.arange(7) * 13.3
        if case != "projected":
            y = [5100005, 5100075.5 if case == "edge_in" else 5100074.5]
        (dest / "q.src").write_text("700055 5100035\n")
        (dest / "sfincs.obs").write_text('700055 5100035 "pool"\n')
    if case == "projected":
        x, y = (axis.astype("f4").astype(float) for axis in (x, y))
    xx, yy = np.meshgrid(x, y)
    rain = np.full(xx.shape, 36.)
    if case in ("gradient", "reversed", "ascii_grid", "all"):
        rain = 10 + xx / 10 + yy / 5
    if case == "pixel":
        rain = np.zeros_like(xx)
        rain[1, 1] = 36
    if case == "ascii_grid":
        with (dest / "rain.ampr").open("w") as stream:
            stream.write("n_cols = 3\nn_rows = 3\nn_quantity = 1\nx_llcorner = -22.5\n"
                         "y_llcorner = -12.5\ndx = 55\ndy = 35\n")
            for t in (0, 2):
                stream.write(f"TIME = {t} minutes since 2026-01-01 00:00:00 +00:00\n")
                np.savetxt(stream, rain[::-1], fmt="%.6f")
        cfg.update(amprfile="rain.ampr")
        return cfg
    fields = {}
    if case == "projected":
        rain = 10 + (xx - 700000) / 10 + (yy - 5100000) / 5
    if kind == "ampr":
        cfg.update(netamprfile="grid.nc")
        fields.update(Precipitation=rain)
    if kind == "amuv" or case == "all":
        cfg.update(netamuamvfile="grid.nc")
        fields.update(eastward_wind=2 + xx / 100, northward_wind=4 + yy / 100)
    if kind == "amp" or case == "all":
        cfg.update(netampfile="grid.nc", baro=1)
        fields.update(barometric_pressure=100000 + xx + 2 * yy)
    grid(dest / "grid.nc", x, y, fields, dtype="f4" if case == "projected" else "f8")
    return cfg


def prepare(case, dest, soil, interface):
    cfg = {}
    if case in ("crop", "crop_allowed", "endpoint", "refined", "subgrid"):
        soil("steady", dest)
        if case in ("refined", "subgrid"):
            with nc.Dataset(dest / "sfincs.nc") as mesh:
                points = list(zip(mesh["mesh2d_face_x"][:], mesh["mesh2d_face_y"][:],
                                  range(1, len(mesh["level"]) + 1)))
            points += [(699999, 5100008, 0), (700008, 5100256, 0)]
            np.savetxt(dest / "lookup.txt", points, fmt="%g %.1f %d")
            cfg.update(srcfile="q.src", disfile="q.dis", store_river_discharge=1)
            (dest / "q.src").write_text("700008 5100008\n700188 5100204\n")
            (dest / "q.dis").write_text("0 0.1 0.2\n3600 0.1 0.2\n")
            inp = dest / "sfincs.inp"
            remove = "inffile|inftype|netamprfile|dtmapout|dthisout|storecumprcp"
            if case == "refined":
                remove += "|sbgfile|zsini"
                cfg.update(zsini=0.05)
            inp.write_text(re.sub(rf"(?m)^({remove}).*?\n", "", inp.read_text()))
            cfg.update(dtmapout=1, dthisout=1)
        else:
            x = np.arange(699968, 700241, 16) if case != "endpoint" else np.arange(699976, 700249, 16)
            y = np.arange(5099968, 5100289, 16)
            grid(dest / "rain.nc", x, y, {"Precipitation": np.where(x < 700120, 48., 72.)}, 2000)
            if case == "crop_allowed":
                cfg.update(allow_partial_rain=1)
    else:
        interface("local" if case in ("netcdf_miss", "skipped") else "ascii", dest)
        if case in WEATHER or case in BAD_AXES or case in ("geographic", "edge_out") or case.startswith("both_"):
            cfg.update(weather(case, dest))
        if case.startswith("both_") or case == "pools":
            if case == "pools":
                mask = np.ones((8, 12))
                mask[:, 6] = 0
                np.savetxt(dest / "grid.msk", mask, fmt="%d")
                (dest / "q.src").write_text("55 35\n55 35\n95 35\n")
            else:
                (dest / "q.src").write_text('55 35\n55 81 "north"\n')
                if case != "both_default":
                    cfg.update(allow_partial_rain=int(case[-2]), allow_invalid_river_sources=int(case[-1]))
            q = np.loadtxt(dest / "q.dis")
            factors = [0.25, 0.75, 2] if case == "pools" else [1, 2]
            np.savetxt(dest / "q.dis", np.column_stack([q[:, 0], q[:, 1:] * factors]))
        elif case in ("netcdf_miss", "skipped"):
            with nc.Dataset(dest / "q.nc", "r+") as data:
                data["x"][:] = -1
            if case == "skipped":
                cfg.update(allow_invalid_river_sources=1)
        elif case in ("west", "north", "remote"):
            point = {"west": "-1 35", "north": "55 81", "remote": "555 350"}[case]
            (dest / "q.src").write_text(f'{point} "test source"\n')
        elif case in ("masked", "boundary"):
            mask = np.ones((8, 12))
            mask[3, 5] = 0 if case == "masked" else 2
            np.savetxt(dest / "grid.msk", mask, fmt="%d")
        elif case in ("regular", "rotated"):
            if case == "regular":
                points = [(0, 0, 1), (55, 35, 44), (10, 10, 10), (119, 79, 96),
                          (-1, 35, 0), (55, -1, 0), (120, 35, 0), (55, 80, 0),
                          (121, 35, 0), (55, 81, 0)]
            else:
                cfg.update(rotation=90)
                points = [(-35, 55, 44), (-5, 5, 1), (-81, 55, 0), (-35, -1, 0)]
                (dest / "q.src").write_text("-35 55\n")
                (dest / "sfincs.obs").write_text('-35 55 "pool"\n')
            np.savetxt(dest / "lookup.txt", points, fmt="%d")
    with (dest / "sfincs.inp").open("a") as stream:
        stream.write("".join(f"{key} = {value}\n" for key, value in cfg.items()))


def reject(case, dest, exe, bmi, device):
    env = dict(os.environ, OMP_NUM_THREADS="1", CUDA_VISIBLE_DEVICES=device or "")
    for name, command in (("cli", [exe]), ("bmi", [bmi, "--reject"])):
        with (dest / f"{name}.log").open("wb") as console:
            result = subprocess.run(command, cwd=dest, stdout=console, stderr=subprocess.STDOUT,
                                    timeout=30, env=env)
        log = dest / "sfincs.log"
        text = log.read_text()
        log.rename(dest / f"{name}-sfincs.log")
        assert result.returncode == (1 if name == "cli" else 0), (case, name, result.returncode)
        assert "Starting simulation" not in text and not (dest / "sfincs_map.nc").exists()
        assert all(message in text for message in REJECT[case]), (case, name, text[-500:])
        if case == "geographic":
            area = float(re.search(r"area ([0-9.E+-]+) m2", text).group(1))
            lat = 45 + (np.arange(8) + 0.5) * 0.001
            np.testing.assert_allclose(area, 111.1111 ** 2 * np.cos(np.deg2rad(lat)).sum(), rtol=1e-5)
        if case == "crop":
            assert re.search(r"area 4096(?:\.0+)? m2, x 700248", text)
        if case.startswith("both_"):
            flags = "00" if case == "both_default" else case[-2:]
            for flag, issue in zip(flags, (RAIN, RIVER)):
                assert ("Warning : " if flag == "1" else "Error   : ") + issue in text
        if name == "bmi":
            assert "BMI returned initialization error" in (dest / "bmi.log").read_text()
    return {"startup_rejected": True}


def check_field(data, target, tolerance):
    values = data[1:]
    assert values.count() == values.size and values.size
    np.testing.assert_allclose(values, np.broadcast_to(target, values.shape), rtol=0, atol=tolerance)


def inspect(case, dest, reference, compare):
    result = {}
    log = (dest / "sfincs.log").read_text()
    lookup = (dest / "lookup.txt").exists()
    if lookup:
        assert "BMI lookup passed" in (dest / "console.log").read_text()
    with nc.Dataset(dest / "sfincs_map.nc") as m, nc.Dataset(dest / "sfincs_his.nc") as h:
        maps = {"zs": 1e-6}
        history = {"point_zs": 1e-6}
        for ds in (m, h):
            assert ds["inp"].allow_partial_rain == int(case in ("crop_allowed", "both_11"))
            assert ds["inp"].allow_invalid_river_sources == int(case in ("skipped", "both_11"))
            np.testing.assert_array_equal(ds["status"][:], 0)
            if case in ("crop_allowed", "endpoint"):
                step = 300 if ds is m else 60
                times = np.arange(0, 3601, step)
            elif case in ("refined", "subgrid"):
                times = np.arange(9)
            else:
                times = np.arange(33 if lookup else 481) / 4
            np.testing.assert_array_equal(ds["time"][:], times)
        if case in ("crop_allowed", "endpoint"):
            x = m["mesh2d_face_x"][:]
            assert (x == 700248).sum() == 16
            if case == "crop_allowed":
                assert "Warning : " + RAIN + "16" in log and "area 4096." in log
                expected = np.where(x > 700240, 0, 48 + 24 * np.clip((x - 700112) / 16, 0, 1))
            else:
                assert RAIN not in log
                expected = 48 + 24 * np.clip((x - 700104) / 16, 0, 1)
            rain = m["cumprcp"][-1]
            assert rain.count() == len(x)
            np.testing.assert_allclose(rain * 1000, expected, rtol=0, atol=0.01)
            maps.update(cumprcp=1e-8, subgrid_volume=2e-5)
        elif case in ("refined", "subgrid"):
            if case == "subgrid":
                maps.update(subgrid_volume=2e-5)
                volume = m["subgrid_volume"][:]
            else:
                with nc.Dataset(dest / "sfincs.nc") as mesh:
                    area = 256 / 4. ** (mesh["level"][:] - 1)
                volume = m["h"][:] * area
            delivered = volume[1] - volume[0]
            np.testing.assert_array_equal(np.flatnonzero(delivered > 1e-4), [0, 495])
            np.testing.assert_allclose(delivered[[0, 495]], [0.1, 0.2], rtol=0, atol=1e-4)
            np.testing.assert_allclose((volume[-1] - volume[0]).sum(), 2.4, atol=0.01)
        else:
            x, y = np.meshgrid(np.arange(5, 120, 10), np.arange(5, 80, 10))
            if case in ("wind", "all"):
                check_field(m["wind_u"], 2 + x / 100, 1e-4)
                check_field(m["wind_v"], 4 + y / 100, 1e-4)
                maps.update(wind_u=1e-4, wind_v=1e-4)
            if case in ("pressure", "all"):
                check_field(m["surface_air_pressure"], 100000 + x + 2 * y, 0.1)
                maps.update(surface_air_pressure=0.1)
            if case in (*WEATHER, "both_11") and case not in ("wind", "pressure"):
                expected = np.full(x.shape, 36.)
                if case in ("gradient", "reversed", "ascii_grid", "projected", "all"):
                    expected = 10 + x / 10 + y / 5
                if case == "pixel":
                    expected = 36 * (1 - abs(x - 60) / 55) * (1 - abs(y - 40) / 35)
                if case == "both_11":
                    expected[:, -1] = 0
                    assert "Warning : " + RAIN + "8" in log
                check_field(m["precipitation_rate"], expected, 0.001)
                if case == "strict":
                    with nc.Dataset(dest.parent / "instant" / "sfincs_map.nc") as ref:
                        compare(m, {"precipitation_rate": 0, "zs": 0}, ref)
                maps.update(precipitation_rate=0.001)
                history.update(point_prcp=0.001)
                if case in ("instant", "strict"):
                    assert "point_cumprcp" not in h.variables
                else:
                    history.update(point_cumprcp=1e-8)
                    np.testing.assert_allclose(h["point_cumprcp"][240, 0], expected[3, 5] / 60000,
                                               atol=1e-8, rtol=0)
            if case in ("pools", "skipped", "both_11", "regular", "rotated"):
                delta = m["h"][-1].astype(float) - m["h"][0]
                first = m["h"][1] - m["h"][0]
                history.update(river_discharge=1e-6)
                if case in ("skipped", "both_11"):
                    assert "Warning : " + RIVER in log
                if case == "skipped":
                    np.testing.assert_allclose(delta, 0, atol=1e-7)
                elif case == "pools":
                    np.testing.assert_array_equal(np.argwhere(first > 1e-5), [[3, 5], [3, 9]])
                    result["pools_m3"] = [float(100 * a.sum()) for a in (delta[:, :6], delta[:, 7:])]
                    np.testing.assert_allclose(result["pools_m3"], [120, 240], atol=0.01, rtol=0)
                else:
                    np.testing.assert_array_equal(np.argwhere(first > 1e-5), [[3, 5]])
                    if case == "both_11":
                        # One high, dry cell retains no surface water.
                        result["river_m3"] = float(100 * delta.sum() - 87 * 100 * 0.0012)
                        np.testing.assert_allclose(result["river_m3"], 120, atol=0.01)
                if not lookup:
                    q = h["river_discharge"][:]
                    assert q.count() == q.size
                    totals = np.trapezoid(q, h["time"][:], axis=0)
                    np.testing.assert_allclose(totals, {"pools": [30, 90, 240], "skipped": [120],
                                                       "both_11": [120, 240]}[case], atol=0.01)
        for ds, fields in ((m, maps), (h, history)):
            if reference:
                filename = "sfincs_map.nc" if ds is m else "sfincs_his.nc"
                with nc.Dataset(reference / case / filename) as ref:
                    result.setdefault("max_errors", {}).update(compare(ds, fields, ref))
            else:
                compare(ds, fields, None)
    return result
