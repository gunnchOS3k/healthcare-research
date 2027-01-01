"""Independently read public decimals, compare vertices and check shared witnesses."""

import csv
from decimal import Decimal as D, ROUND_HALF_EVEN, ROUND_HALF_UP, localcontext
from fractions import Fraction as F
import importlib.util
from itertools import product
from pathlib import Path
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
HIST = HERE.parent / "signal_reference"
OUT = HERE / "results"
spec = importlib.util.spec_from_file_location("precision_bounds_runner", HERE / "precision.py")
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
HALF = D(".5")
MM = D(10)**6
FIELDS = ["xy", "xz", "yx", "yz", "zx", "zy"]
LABELS = ("mu_max", "eta_max", "mu_l2", "eta_l2")


def load(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def key(r):
    return r["sensor"], r["system"], r["calibration"]


def raw():
    targets = {(x["system"], x["calibration"]): x for x in load(HIST / "targets.csv")}
    for sensor, file in (("gyro", HIST / "inputs/coefficients.csv"), ("accel", HERE / "acc.csv")):
        for r in load(file):
            ident = sensor, r["system"], r["calibration"]
            cells = r if sensor == "accel" else targets[ident[1:]]
            yield ident, [D(r[c])*D("1e9") for c in FIELDS], [D(cells[k])*MM for k in LABELS]


def decompose(values):
    xy, xz, yx, yz, zx, zy = values
    mu = ((yz+zy)/2, (xz+zx)/2, (xy+yx)/2)
    eta = ((zy-yz)/2, (xz-zx)/2, (yx-xy)/2)
    return mu, eta


def four(mu, eta):
    return [max(map(abs, mu)), max(map(abs, eta)),
            sum(a*a for a in mu).sqrt(), sum(a*a for a in eta).sqrt()]


def six(c, rule):
    return c.quantize(D(1).scaleb(c.adjusted()-5), rounding=rule)


def binary_grid(a, b):
    """Interior samples of the actual two coefficients, no diamond formula."""
    options = set()
    offsets = [D(i)/40 for i in range(-19, 20)]
    for dx, dy in product(offsets, repeat=2):
        x, y = a+dx, b+dy
        mu, eta = (x+y)/2, (x-y)/2
        u, v = six(mu, ROUND_HALF_EVEN), six(eta, ROUND_HALF_EVEN)
        if abs(mu-u) < D(5).scaleb(mu.adjusted()-6) and abs(eta-v) < D(5).scaleb(eta.adjusted()-6):
            options.add((u, v))
    return options


class Assessment(unittest.TestCase):
    def setUp(self):
        self.ctx = localcontext()
        self.ctx.__enter__().prec = 60
        self.addCleanup(self.ctx.__exit__, None, None, None)
        self.bounds = {(*key(r), r["quantity"]): r for r in load(OUT / "bounds.csv")}

    def test_signed_axes_units_and_historical_tolerance(self):
        rows = {(key(r), r["axis"]): r for r in load(OUT / "components.csv")}
        self.assertEqual(len(rows), 36)
        self.assertEqual(len(self.bounds), 48)
        failures = set()
        for ident, values, targets in raw():
            mu, eta = decompose(values)
            for i, axis in enumerate("xyz"):
                r = rows[ident, axis]
                self.assertEqual((D(r["mu_nrad"]), D(r["eta_nrad"])), (mu[i], eta[i]))
                self.assertEqual(D(r["first_nrad"]), mu[i]+eta[i])
                self.assertEqual(D(r["second_nrad"]), mu[i]-eta[i])
            for k, c, goal in zip(LABELS, four(mu, eta), targets):
                row = self.bounds[(*ident, k)]
                self.assertEqual(goal, D(row["target_mrad"])*MM)
                self.assertLessEqual(abs(c-D(row["center_mrad"])*MM), D("0.0000005"))
                if ident[0] == "gyro":
                    self.assertEqual(int(abs(c-goal) <= 10), int(row["original_10_nrad"]))
                    if abs(c-goal) > 10:
                        failures.add((*ident, k))
        self.assertEqual(failures, {("gyro", "3", "2", "eta_max"), ("gyro", "3", "2", "eta_l2")})

    def test_all_64_vertices_per_matrix(self):
        # Each signed component has a constant sign here, and its two inputs
        # are disjoint from the other axes, so vertices attain extrema.
        for ident, values, targets in raw():
            self.assertTrue(all(abs(x) > 1 for v in decompose(values) for x in v))
            for radius, field in ((D(0), "center"), (HALF, "half"), (D(1), "full")):
                combinations = product((-radius, radius), repeat=6)
                norms = [four(*decompose([a+b for a, b in zip(values, shifts)]))
                         for shifts in combinations]
                for k, sample, t in zip(LABELS, zip(*norms), targets):
                    r = self.bounds[(*ident, k)]
                    lo, hi = min(sample), max(sample)
                    separation = max(t-hi, lo-t)-max(radius, HALF)
                    state = "outside" if separation > 0 else "edge" if separation == 0 else "inside"
                    self.assertEqual(state, r[field+"_match"])
                    if field == "half":
                        for x, prefix in ((lo, "lo"), (hi, "hi")):
                            exact = F(r[prefix+"_squared_nrad2"])
                            self.assertEqual(x, (D(exact.numerator)/D(exact.denominator)).sqrt())
                        self.assertEqual(max(D(0), separation).quantize(D("1e-9")), D(r["extra_output_nrad"]))

    def test_six_place_predictions_against_decimal(self):
        for ident, values, targets in raw():
            vectors = decompose(values)
            for suffix, policy in (("even", ROUND_HALF_EVEN), ("away", ROUND_HALF_UP)):
                final = [six(c, policy) for c in four(*vectors)]
                components = four(*[[six(v, policy) for v in vec] for vec in vectors])
                for name, numbers in (("final", final), ("components", components)):
                    for k, x, t in zip(LABELS, numbers, targets):
                        r = self.bounds[(*ident, k)]
                        y = x.quantize(D(1), rounding=policy)
                        self.assertEqual(y, D(r[name+"_"+suffix+"_mrad"])*MM)
                        self.assertEqual(int(y == t), int(r[name+"_"+suffix+"_match"]))

    def test_witness_reconstructs_same_six_inputs_and_four_targets(self):
        witnesses = load(OUT / "witness.csv")
        self.assertEqual(len(witnesses), 36)
        for ident, values, targets in raw():
            rows = [r for r in witnesses if key(r) == ident]
            self.assertEqual([r["axis"] for r in rows], list("xyz"))
            chosen = {r[n]: D(r[n+"_example_nrad"]) for n in ("first", "second") for r in rows}
            inputs = [chosen[c] for c in FIELDS]
            self.assertTrue(all(abs(v-w) < HALF for v, w in zip(inputs, values)))
            prepared = []
            for name, vector in zip(("mu", "eta"), decompose(inputs)):
                rounded = [six(c, ROUND_HALF_UP) for c in vector]
                self.assertEqual(rounded, [D(r[name+"_grid_nrad"]) for r in rows])
                for c, q in zip(vector, rounded):
                    self.assertLess(abs(c-q), D(5).scaleb(c.adjusted()-6))
                prepared.append(rounded)
            self.assertTrue(all(abs(v-t) < HALF for v, t in zip(four(*prepared), targets)))

    def test_grid_sweep_on_original_coefficients(self):
        joint = {key(r): r for r in load(OUT / "joint.csv")}
        for ident, (xy, xz, yx, yz, zx, zy), targets in raw():
            possible = binary_grid(zy, yz), binary_grid(xz, zx), binary_grid(yx, xy)
            count = 0
            for combo in product(*possible):
                predictions = four(*zip(*combo))
                count += all(abs(x-y) < HALF for x, y in zip(predictions, targets))
            self.assertGreater(count, 0)
            self.assertEqual(count, int(joint[ident]["strict_four_matches"]))

    def test_edge_negative_crossing_and_incompatible_shifts(self):
        self.assertEqual(p.component(F("-656392.5"), "even"), -656392)
        self.assertEqual(p.component(F("-656392.5"), "away"), -656393)
        self.assertEqual(p.component(F(11960368), "even"), 11960400)
        self.assertEqual(p.component(F(0), "even"), 0)
        self.assertEqual(p.bounds([F("-0.25"), F("0.1"), F(0)], "max", F(".5")), (0, F(9, 16)))
        self.assertEqual(p.match((F(25), F("30.25")), F(6)), "edge")
        self.assertEqual(p.match((F(25), F("30.24999999999999999999")), F(6)), "outside")
        # Both standalone shifts need >= 0.3 nrad. They cannot coexist.
        c = F("400000.2")
        self.assertTrue(any(x[0] == 400001 for x in p.windows(c)))
        self.assertFalse(any(x[0] == x[1] == 400001 for x in p.pair_choices(c, c)))

    def test_lone_gyro_edge_needs_mixed_ties(self):
        values = next(v for i, v, t in raw() if i == ("gyro", "1", "2"))
        candidates = values.copy()
        candidates[2] += HALF
        candidates[0] -= HALF
        self.assertEqual(four(*decompose(candidates))[1], D("4312070.5"))
        for policy, inputs_ok, target_ok in ((ROUND_HALF_UP, True, False), (ROUND_HALF_EVEN, False, True)):
            self.assertEqual([x.quantize(D(1), rounding=policy) for x in candidates] == values, inputs_ok)
            self.assertEqual(D("4312070.5").quantize(D(1), rounding=policy) == 4312070, target_ok)

    def test_complete_summary(self):
        for summary in load(OUT / "summary.csv"):
            sensor = summary["sensor"]
            cells = [v for k, v in self.bounds.items() if k[0] == sensor]
            self.assertEqual(len(cells), 24)
            for field in ["center", "half", "full"]:
                for result in ["inside", "edge", "outside"]:
                    self.assertEqual(sum(r[field+"_match"] == result for r in cells),
                                     int(summary[field+"_"+result]))
            for field in ["final_even", "final_away", "components_even", "components_away"]:
                self.assertEqual(sum(r[field+"_mrad"] == r["target_mrad"] for r in cells),
                                 int(summary[field]))
            self.assertEqual(int(summary["joint_strict_of_six"]), 6)

    def test_byte_rebuild(self):
        with tempfile.TemporaryDirectory(dir=HERE) as d:
            fresh = Path(d) / "rebuild"
            p.generate(fresh)
            self.assertEqual({f.name: f.read_bytes() for f in fresh.iterdir()},
                             {f.name: f.read_bytes() for f in OUT.iterdir()})
            with self.assertRaises(FileExistsError):
                p.generate(fresh)


if __name__ == "__main__":
    unittest.main()
