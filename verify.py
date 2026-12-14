"""Reproduce the finite verification experiment in the manuscript."""

from fractions import Fraction
from math import comb, factorial
from itertools import product
from collections import Counter
import json
from pathlib import Path
import numpy as np
from mobile import compute, number
from estatpython import fisher, mcnemar


def exact(limit=24):
    # Factorial form from the two margins. No call to the implementation's
    # integer weight or tail selection functions.
    facts = [factorial(i) for i in range(limit + 1)]
    total = ties = 0
    changed = Counter()
    max_error = 0.0
    counts = []
    for n in range(2, limit + 1):
        for r in range(1, n):
            for k in range(1, n):
                tables = [
                    (a, r - a, k - a, n - r - k + a)
                    for a in range(max(0, r + k - n), min(r, k) + 1)
                ]
                scale = Fraction(
                    facts[r] * facts[n - r] * facts[k] * facts[n - k], facts[n]
                )
                probs = [
                    scale / (facts[a] * facts[b] * facts[c] * facts[d])
                    for a, b, c, d in tables
                ]
                assert sum(probs) == 1
                for t, w in zip(tables, probs):
                    ref = sum(x for x in probs if x <= w)
                    actual = fisher(*t).p
                    max_error = max(max_error, abs(actual - float(ref)))
                    total += 1
                    ties += probs.count(w) > 1
                    for digits in range(1, 7):
                        shown = float(number(actual, "fixed", digits))
                        if (shown <= 0.05) != (actual <= 0.05):
                            changed[digits] += 1
        counts.append([n, total] + [changed[d] for d in range(1, 7)])
    return dict(
        tables=total,
        mass_ties=ties,
        max_absolute_error=max_error,
        changes=dict(changed),
        cumulative=counts,
    )


def signs():
    checks = 0
    for m in range(13):
        c = Counter(map(sum, product((0, 1), repeat=m)))
        for b in range(m + 1):
            direct = (
                sum(n for k, n in c.items() if abs(2 * k - m) >= abs(2 * b - m)) / 2**m
            )
            assert mcnemar(1, b, m - b, 0).p == direct
            checks += 1
    return checks


def flatten(o, root=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from flatten(v, root + "/" + k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from flatten(v, root + "/" + str(i))
    else:
        yield root, o


def compare(file):
    menu = json.loads(
        Path(__file__).with_name("menu.js").read_text(encoding="utf8").strip()[11:-1]
    )
    records = json.loads(Path(file).read_text(encoding="utf8"))
    assert len(records) == len(menu) == 100
    largest = 0.0
    count = 0
    other = 0
    diff = 0
    largest_p = 0.0
    p_count = 0
    ids = []
    for m, (i, raw, error, *_) in zip(menu, records):
        assert m["id"] == i and raw is not None, (i, error)
        fields = {
            f["key"]: 199 if f["key"] == "reps" else f["example"] for f in m["fields"]
        }
        native = dict(flatten(compute(i, fields)))
        wasm = dict(flatten(raw))
        assert native.keys() == wasm.keys()
        for key, v in native.items():
            if type(v) not in (float, int):
                assert v == wasm[key]
                other += 1
                continue
            delta = abs(v - wasm[key])
            count += 1
            largest = max(largest, delta / (1 + abs(v)))
            if "/p" in key.split("/statistic")[0] and "p" in key.split("/"):
                p_count += 1
                largest_p = max(largest_p, delta)
            diff += int(delta > 0)
            if delta > 1e-10 * (1 + abs(v)):
                ids.append((i, key, v, wasm[key]))
    return dict(
        numeric=count,
        other=other,
        nonidentical=diff,
        max_scaled_error=largest,
        p_values=p_count,
        max_p_error=largest_p,
        exceptions=ids,
    )


if __name__ == "__main__":
    import sys

    print(json.dumps(exact()))
    print("McNemar two-sided checks", signs())
    for path in sys.argv[1:]:
        print(path, json.dumps(compare(path)))
