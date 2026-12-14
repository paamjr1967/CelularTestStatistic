"""Mobile adapter for CelularTestStatistic. Numerical work stays in Python."""

import inspect
import json
import math
from decimal import Decimal, localcontext
import numpy as np
from scipy import stats
import catalogue as cat

VERSION = "1.0.0"
CDFS = {"norm": stats.norm.cdf, "uniform": stats.uniform.cdf, "expon": stats.expon.cdf}
INTEGERS = set("k n h m reps seed bins estimated ddof lag".split())


def plain(v):
    if isinstance(v, dict):
        return {k: plain(x) for k, x in v.items()}
    if isinstance(v, (tuple, list, np.ndarray)):
        return [plain(x) for x in v]
    if isinstance(v, np.generic):
        return v.item()
    return v


def number(x, mode="standard", places=4):
    """Round for display only. Handle carries across engineering decades."""
    if mode == "standard":
        return str(x)
    if not 0 <= places <= 12:
        raise ValueError("Use 0 to 12 places.")
    if mode == "fixed":
        return format(x, f".{places}f")
    if mode == "scientific":
        return format(x, f".{places}e")
    if mode != "engineering":
        raise ValueError("Unknown display mode.")
    with localcontext() as ctx:
        ctx.prec = 1100
        d = Decimal.from_float(float(x))
        e = 3 * (d.adjusted() // 3) if d else 0
        m = d.scaleb(-e)
        if abs(round(m, places)) >= 1000:
            m = m.scaleb(-3)
            e += 3
        return f"{m:.{places}f}e{e:+03d}"


def display(v, mode, places):
    if isinstance(v, dict):
        return {k: display(z, mode, places) for k, z in v.items()}
    if isinstance(v, list):
        return [display(z, mode, places) for z in v]
    if type(v) in (int, float):
        return number(v, mode, places)
    return v


def compute(i, fields):
    func = cat.TESTS[i]
    params = inspect.signature(func).parameters
    if set(fields) != set(params):
        raise ValueError("Check required fields.")
    kw = {}
    for key, v in fields.items():
        if key == "cdf":
            if v not in CDFS:
                raise ValueError("Choose a reference distribution.")
            kw[key] = CDFS[v] if i == 75 else v
            continue
        if key in ("greater", "upper"):
            if type(v) != bool:
                raise ValueError("Select a tail.")
            kw[key] = v
            continue
        a = np.asarray(v, dtype=float)
        if a.size < 1 or a.size > 20000 or not np.isfinite(a).all():
            raise ValueError(f"{key}: enter 1–20,000 finite values.")
        if key in INTEGERS:
            if a.ndim or not float(v).is_integer() or v < 0:
                raise ValueError(f"{key}: use a nonnegative integer.")
            v = int(v)
        if key in ("n", "m", "bins", "reps", "lag") and v < 1:
            raise ValueError(f"{key} must be positive.")
        if key == "reps" and v > 99999:
            raise ValueError("At most 99,999 replicates.")
        if key == "bins" and not 2 <= v <= 1000:
            raise ValueError("Use 2–1,000 bins.")
        if key in ("cells", "first", "second", "counts") and (
            a.min() < 0 or a.max() > 10**7 or (a % 1).any()
        ):
            raise ValueError(f"{key}: use whole counts from 0 to 10,000,000.")
        if i in (23, 39, 40, 84) and a.shape != (2, 2):
            raise ValueError("Use exactly two rows and two columns.")
        if key == "cells" and i == 39 and a.sum() > 10000:
            raise ValueError("Exact table limit: 10,000 observations.")
        if (
            key
            in ("sigma", "sigma_x", "sigma_y", "s0", "s1", "var0", "t", "u", "rate0")
            and v <= 0
        ):
            raise ValueError(f"{key} must be positive.")
        if i in (13, 14) and key in ("n", "m") and v <= 3:
            raise ValueError("Each sample needs at least four observations.")
        if i in (13, 14) and key in ("r", "rho", "s") and abs(v) >= 1:
            raise ValueError("Correlations must lie strictly between −1 and 1.")
        kw[key] = v
    if i in (60, 61, 62, 90, 91):
        key = {60: "mu", 61: "s", 62: "p", 90: "p", 91: "r"}[i]
        if kw[key + "0"] == kw[key + "1"]:
            raise ValueError("The two hypotheses must differ.")
    if i in (10, 11, 12, 17, 46, 48, 58, 59, 81, 82) and len(kw["x"]) != len(kw["y"]):
        raise ValueError("Matched samples need equal lengths.")
    if i in (78, 80, 86, 87) and (np.ndim(kw["x"]) != 3 or min(np.shape(kw["x"])) < 2):
        raise ValueError("Use at least two levels per factor and two replicates.")
    if (
        i in (22, 26, 27, 28, 29, 30, 31, 32, 34, 51, 54, 55, 56, 57, 99, 100)
        and len(kw["g"]) < 2
    ):
        raise ValueError("Supply at least two groups.")
    if i in (18, 19, 85):
        if i == 18 and (
            len(kw["x"][0]) != len(kw["y"][0]) or min(len(kw["x"]), len(kw["y"])) < 2
        ):
            raise ValueError("Use matching columns and at least two cases per group.")
        if i == 19 and len(kw["centres"]) != 2:
            raise ValueError("Use two centre rows.")
        if i == 85 and len(kw["predictors"]) != len(kw["y"]):
            raise ValueError("One response per predictor row required.")
    return plain(func(**kw))


def handle(payload):
    item = json.loads(payload)
    raw = item.get("raw")
    if raw is None:
        raw = compute(item["id"], item["fields"])
    return json.dumps(
        {"raw": raw, "shown": display(raw, item["mode"], item["places"])},
        allow_nan=False,
    )
