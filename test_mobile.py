import unittest
import json
from pathlib import Path
from mobile import number, compute, handle
from verify import signs


class MobileChecks(unittest.TestCase):
    def test_reference_probability(self):
        self.assertEqual(compute(39, {"cells": [[4, 0], [0, 4]]})["p"], 2 / 70)

    def test_rendering_boundary(self):
        raw = compute(39, {"cells": [[5, 1], [5, 13]]})
        self.assertGreater(raw["p"], 0.05)
        self.assertEqual(number(raw["p"], "fixed", 2), "0.05")
        for mode in ("standard", "fixed", "scientific", "engineering"):
            response = json.loads(
                handle(json.dumps(dict(raw=raw, mode=mode, places=2)))
            )
            self.assertEqual(response["raw"], raw)

    def test_carry(self):
        self.assertEqual(number(999.9999, "engineering", 2), "1.00e+03")
        self.assertEqual(number(-0.0000123, "engineering", 2), "-12.30e-06")
        self.assertEqual(number(0, "engineering", 1), "0.0e+00")

    def test_extremes(self):
        for v in [5e-324, 1e-300, 1e-9, 1.0, 1e22, 1.7976931348623157e308]:
            m, e = number(v, "engineering", 6).split("e")
            self.assertEqual(int(e) % 3, 0)
            self.assertTrue(1 <= float(m) < 1000)

    def test_input_checks(self):
        for a in (
            [[1, 2, 3]],
            [[1, 2], [-1, 1]],
            [[2, 0.3], [0, 0]],
            [[12345, 2], [2, 4]],
        ):
            self.assertRaises(ValueError, compute, 39, {"cells": a})
        self.assertRaises(ValueError, compute, 10, {"x": [1, 2], "y": [3]})
        self.assertRaises(ValueError, compute, 1, {"x": [1, 2], "sigma": -1, "mu": 0})

    def test_signs(self):
        self.assertEqual(signs(), 91)

    def test_menu(self):
        menu = json.loads(
            Path(__file__)
            .with_name("menu.js")
            .read_text(encoding="utf8")
            .strip()[11:-1]
        )
        self.assertEqual([x["id"] for x in menu], list(range(1, 101)))
        for item in menu:
            fields = {
                f["key"]: 199 if f["key"] == "reps" else f["example"]
                for f in item["fields"]
            }
            out = compute(item["id"], fields)
            self.assertTrue(json.dumps(out, allow_nan=False))
