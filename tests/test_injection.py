"""Unit tests for the NB3 gap generator (src/injection.py) and cleaners (src/cleaners.py)."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import cleaners  # noqa: E402
import injection as inj  # noqa: E402

nan = np.nan


class GapModel(unittest.TestCase):
    def test_interior_runs_only_and_campus_episodes(self):
        x = np.ones((4, 40))
        x[0, :5] = nan                  # leading: not a gap
        x[0, 10:13] = nan               # interior gap of 3
        x[1, 20:22] = -0.01             # code: a gap of 2
        x[2, 35:] = nan                 # trailing: not a gap
        x[:, 30] = nan                  # campus-wide hour (all 4 missing)
        m = inj.gap_model(x)
        self.assertEqual(m["n_campus_episodes"], 1)
        self.assertEqual(m["sim_lengths"].tolist(), [1])
        self.assertEqual(sorted(m["building_lengths"].tolist()), [2, 3])     # the hour-30 runs touch the episode
        self.assertAlmostEqual(m["p_sim"], 1 / 3)


class Inject(unittest.TestCase):
    def model(self, p_sim=0.0):
        return dict(p_sim=p_sim, building_lengths=np.array([1, 2, 5]), sim_lengths=np.array([3]))

    def test_rate_eligibility_and_no_overlap(self):
        elig = np.zeros((5, 1000), bool)
        elig[:, 100:900] = True
        elig[2, 400:500] = False
        mask, ev = inj.inject(np.random.default_rng(100), elig, 0.08, self.model(0.2))
        self.assertTrue((mask <= elig).all())                                 # only eligible cells
        self.assertGreaterEqual(mask.sum(), round(0.08 * elig.sum()))
        self.assertLess(mask.sum(), round(0.08 * elig.sum()) + 5 * 3 + 1)    # overshoot at most one event
        self.assertEqual(sum(e["cells"] for e in ev), mask.sum())           # events never overlap
        self.assertTrue(any(e["kind"] == "simultaneous" for e in ev))

    def test_same_seed_same_mask(self):
        elig = np.ones((3, 500), bool)
        a, _ = inj.inject(np.random.default_rng(101), elig, 0.02, self.model(0.1))
        b, _ = inj.inject(np.random.default_rng(101), elig, 0.02, self.model(0.1))
        c, _ = inj.inject(np.random.default_rng(102), elig, 0.02, self.model(0.1))
        self.assertTrue(np.array_equal(a, b))
        self.assertFalse(np.array_equal(a, c))

    def test_lengths_that_fit_nowhere_are_redrawn(self):
        elig = np.zeros((1, 100), bool)
        elig[0, 10:13] = True                                               # only 3 eligible hours in a row
        m = dict(p_sim=0.0, building_lengths=np.array([1, 50]), sim_lengths=np.array([]))
        mask, ev = inj.inject(np.random.default_rng(103), elig, 0.5, m)
        self.assertTrue(all(e["length"] == 1 for e in ev))


class Cleaners(unittest.TestCase):
    def test_seasonal_naive_takes_the_previous_week_first(self):
        x = np.arange(600.0)
        x[400] = nan
        x[50] = nan                                                          # no earlier week: next week
        y = cleaners.seasonal_naive(x)
        self.assertEqual(y[400], 400 - 168)
        self.assertEqual(y[50], 50 + 168)

    def test_c_lin_fills_short_gaps_only(self):
        x = np.arange(20.0)[None, :]
        x[0, 3:5] = nan
        x[0, 10:14] = nan
        y, ch = cleaners.run("C-lin", x, "E")
        self.assertEqual(y[0, 3:5].tolist(), [3.0, 4.0])
        self.assertTrue(np.isnan(y[0, 10:14]).all())
        self.assertFalse(ch.any())

    def test_c_heew_reports_replaced_values(self):
        x = np.tile(np.r_[np.full(23, 10.0), 100.0], 30)[None, :]           # 100 > 5 x Q75 = 50: replaced
        y, ch = cleaners.run("C-HEEW", x, "E")
        self.assertTrue(ch[0, 23] and not ch[0, 0])
        self.assertEqual(y[0, 23], 10.0)


if __name__ == "__main__":
    unittest.main()
