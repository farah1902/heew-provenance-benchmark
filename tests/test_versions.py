"""Unit tests for the HEEW-R rules R1-R8, the V1/V3 aggregate rule, flags B and C, and the V3 cleaning (NB2 gate).

Run from the repository root:  python -E -P -X utf8 -m unittest discover -s tests -v
"""
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import versions as vs  # noqa: E402
from provenance import campus_dip_flags, campus_gap_flags  # noqa: E402
from versions import MISSING, NI, PRESENT, SYNTH  # noqa: E402

nan = np.nan


class R1Missing(unittest.TestCase):
    def test_empty_and_codes_are_missing(self):
        got = vs.r1_missing(np.array([nan, -0.01, -1.0, -0.02, 0.0, 5.0, -0.005]))
        self.assertEqual(got.tolist(), [True, True, True, True, False, False, False])


class R2NotInstalled(unittest.TestCase):
    def test_leading_run_only(self):
        miss = np.array([True, True, False, True, False])
        self.assertEqual(vs.r2_not_installed(miss).tolist(), [True, True, False, False, False])

    def test_whole_column_and_rows(self):
        miss = np.array([[True, True, True], [False, True, True], [True, False, False]])
        self.assertEqual(vs.r2_not_installed(miss).tolist(),
                         [[True, True, True], [False, False, False], [True, False, False]])

    def test_trailing_and_interior_runs_stay_missing(self):
        miss = np.array([False, True, True, False, True])
        self.assertFalse(vs.r2_not_installed(miss).any())


class R3Negative(unittest.TestCase):
    def test_small_negative_values_only(self):
        got = vs.r3_negative(np.array([-0.005, -0.0099, -0.01, -1.0, 0.0, 2.0, nan]))
        self.assertEqual(got.tolist(), [True, True, False, False, False, False, False])


class R4ZeroRuns(unittest.TestCase):
    def test_interior_runs_of_24h_or_more(self):
        x = np.r_[1.0, np.zeros(30), 2.0, np.zeros(23), 3.0, np.zeros(40)]
        z = vs.r4_zero_flags(x)
        self.assertEqual(int(z.sum()), 30)
        self.assertTrue(z[1:31].all())
        self.assertFalse(z[32:55].any())          # 23 h: too short
        self.assertFalse(z[56:].any())            # after the last positive value

    def test_leading_zeros_are_not_flagged(self):
        x = np.r_[np.zeros(50), 1.0, 2.0]
        self.assertFalse(vs.r4_zero_flags(x).any())


class R5GrossOutliers(unittest.TestCase):
    def test_sentinels_and_ten_times_p999(self):
        x = np.r_[np.arange(1.0, 10_001.0), 1.29e36, 1e7, 500_000.0, 20_000.0]
        mask, thr = vs.r5_gross_outliers(x[None, :])
        self.assertTrue(mask[0, 10_000] and mask[0, 10_001] and mask[0, 10_002])
        self.assertFalse(mask[0, 10_003])          # a real peak at 2 x max is kept
        self.assertFalse(mask[0, :10_000].any())
        self.assertTrue(90_000 < thr[0] < 110_000)  # 10 x p99.9 of the positive valid readings

    def test_row_without_positive_values(self):
        mask, thr = vs.r5_gross_outliers(np.array([[0.0, 0.0, nan, -0.01]]))
        self.assertFalse(mask.any())
        self.assertTrue(np.isinf(thr[0]))


class R6ShortGaps(unittest.TestCase):
    def test_linear_fill_of_gaps_up_to_3h(self):
        x = np.array([1.0, nan, nan, 4.0, nan, nan, nan, nan, 9.0, nan])
        y, S = vs.r6_fill_short_gaps(x, 3)
        np.testing.assert_allclose(y[:4], [1, 2, 3, 4])
        self.assertTrue(np.isnan(y[4:8]).all())    # 4 h gap stays missing
        self.assertTrue(np.isnan(y[9]))            # no value on the right
        self.assertEqual(S.tolist(), [False, True, True] + [False] * 7)

    def test_leading_gap_and_unfillable_cells(self):
        x = np.array([nan, 2.0, nan, 4.0, nan, 6.0])
        fillable = np.array([True, True, True, True, False, True])
        y, S = vs.r6_fill_short_gaps(x, 3, fillable)
        self.assertTrue(np.isnan(y[0]))
        self.assertEqual(y[2], 3.0)
        self.assertTrue(np.isnan(y[4]))
        self.assertEqual(S.tolist(), [False, False, True, False, False, False])


class R7Aggregate(unittest.TestCase):
    def test_sum_completeness_and_status(self):
        values = np.array([[1.0, 2.0, nan, nan, nan], [10.0, nan, 5.0, nan, nan], [nan, nan, nan, nan, 7.0]])
        status = np.array([[PRESENT, PRESENT, MISSING, NI, NI],
                           [PRESENT, MISSING, SYNTH, NI, NI],
                           [NI, NI, NI, NI, PRESENT]])
        w = np.array([1.0, 3.0, 2.0])
        val, comp, st = vs.r7_aggregate(values, status, w)
        np.testing.assert_allclose(val[[0, 1, 2, 4]], [11.0, 2.0, 5.0, 7.0])
        self.assertTrue(np.isnan(val[3]))
        np.testing.assert_allclose(comp[[0, 1, 2, 4]], [1.0, 0.25, 0.0, 1.0])
        self.assertEqual(st.tolist(), [PRESENT, PRESENT, PRESENT, NI, PRESENT])

    def test_missing_when_no_member_has_a_value(self):
        values = np.array([[nan], [nan]])
        status = np.array([[MISSING], [NI]])
        val, comp, st = vs.r7_aggregate(values, status, np.array([1.0, 1.0]))
        self.assertEqual(st.tolist(), [MISSING])
        self.assertTrue(np.isnan(val[0]))


class R8Weather(unittest.TestCase):
    def test_impossible_values_fill_and_rename(self):
        n = 12
        df = pd.DataFrame({c: np.arange(1.0, n + 1) for c in vs.WVARS})
        df.loc[3, ["Temperature", "Dew Point", "Humidity"]] = 0.0     # impossible hour -> missing -> filled
        df.loc[5, "Pressure"] = 0.0                                    # impossible -> missing -> filled
        df.loc[6:9, "Wind Speed"] = nan                                # 4 h gap stays missing
        df.loc[0, "Precip"] = 0.0                                      # a real 0 stays
        v, st = vs.r8_weather(df)
        self.assertIn("StationPressure", v.columns)
        self.assertNotIn("Pressure", v.columns)
        self.assertEqual(v.loc[3, "Temperature"], 4.0)
        self.assertEqual(st.loc[3, "Temperature"], SYNTH)
        self.assertEqual(v.loc[5, "StationPressure"], 6.0)
        self.assertTrue(v.loc[6:9, "Wind Speed"].isna().all())
        self.assertTrue((st.loc[6:9, "Wind Speed"] == MISSING).all())
        self.assertEqual(v.loc[0, "Precip"], 0.0)

    def test_zero_temperature_alone_is_kept(self):
        df = pd.DataFrame({c: [5.0, 0.0, 5.0] for c in vs.WVARS})
        df["Dew Point"] = [5.0, 3.0, 5.0]
        v, st = vs.r8_weather(df)
        self.assertEqual(v.loc[1, "Temperature"], 0.0)
        self.assertEqual(st.loc[1, "Temperature"], PRESENT)


class V1Aggregate(unittest.TestCase):
    def test_complete_members_only(self):
        values = np.array([[1.0, 1.0, nan, nan], [2.0, nan, nan, 3.0]])
        status = np.array([[PRESENT, PRESENT, NI, NI], [PRESENT, MISSING, NI, PRESENT]])
        val, st = vs.complete_aggregate(values, status)
        self.assertEqual(st.tolist(), [PRESENT, MISSING, NI, PRESENT])
        np.testing.assert_allclose(val[[0, 3]], [3.0, 3.0])
        self.assertTrue(np.isnan(val[1]) and np.isnan(val[2]))


class FlagsBC(unittest.TestCase):
    def test_gap_and_boundary_hours(self):
        raw = np.ones((4, 8))
        raw[:, 3] = nan                      # all 4 active buildings missing -> G
        raw[:3, 4] = -0.01                   # 3 of 4 -> G
        raw[:1, 6] = nan                     # 1 of 4 -> not G
        f = campus_gap_flags(raw)
        self.assertEqual(f.G.tolist(), [False, False, False, True, True, False, False, False])
        self.assertEqual(f.B.tolist(), [False, False, True, False, False, True, False, False])

    def test_dip_needs_both_conditions_and_not_B(self):
        n = 168 + 6
        raw = np.full((2, n), 10.0)
        raw[:, 168 + 2] = 2.0                # one-hour dip: below week-earlier and neighbours -> C
        raw[:, 168 + 4:] = 3.0               # step down: below week-earlier only at its first hour? neighbours low too
        B = np.zeros(n, bool)
        f = campus_dip_flags(raw, B)
        self.assertTrue(f.C[168 + 2])
        self.assertFalse(f.C[168 + 5])       # (b) fails: the next hour is as low
        self.assertFalse(f.C[:168].any())    # no week-earlier value
        B[168 + 2] = True
        self.assertFalse(campus_dip_flags(raw, B).C[168 + 2])


class V3Cleaning(unittest.TestCase):
    def test_zero_runs_anywhere(self):
        x = np.r_[np.zeros(24), 1.0, np.zeros(23), nan, np.zeros(30)]
        z = vs.zero_runs_any(x)[0]
        self.assertTrue(z[:24].all() and z[-30:].all())
        self.assertFalse(z[25:48].any())

    def test_shesd_finds_a_spike(self):
        rng = np.random.default_rng(0)
        t = np.arange(24 * 60)
        x = 100 + 20 * np.sin(2 * np.pi * t / 24) + rng.normal(0, 1, len(t))
        x[500] += 60
        x[900] -= 60
        a = set(vs.shesd(x).tolist())
        self.assertTrue({500, 900} <= a)
        self.assertLessEqual(len(a), int(0.02 * len(x)))

    def test_stl_periodic_matches_statsmodels(self):
        from statsmodels.tsa.seasonal import STL
        rng = np.random.default_rng(1)
        t = np.arange(24 * 40)
        x = 50 + 0.01 * t + 10 * np.sin(2 * np.pi * t / 24) + rng.normal(0, 2, len(t))
        x[100] += 40
        s, tr = vs.stl_periodic(x)
        n = len(x)
        f = STL(x, period=24, seasonal=10 * n + 1, seasonal_deg=0, trend=37, trend_jump=4,
                robust=True).fit(inner_iter=1, outer_iter=15)
        self.assertLess(np.abs(s - f.seasonal).max(), 1e-4)
        self.assertLess(np.abs(tr - f.trend).max(), 1e-4)

    def test_short_or_constant_series(self):
        self.assertEqual(len(vs.shesd(np.ones(500))), 0)
        self.assertEqual(len(vs.shesd(np.arange(30.0))), 0)


class Hashing(unittest.TestCase):
    def test_content_hash_depends_on_dtype_shape_values(self):
        a = np.arange(6.0)
        self.assertEqual(vs.array_sha256(a), vs.array_sha256(a.copy()))
        self.assertNotEqual(vs.array_sha256(a), vs.array_sha256(a.reshape(2, 3)))
        self.assertNotEqual(vs.array_sha256(a), vs.array_sha256(a.astype(np.float32)))

    def test_object_arrays_are_refused(self):
        with self.assertRaises(TypeError):
            vs.array_sha256(np.array(pd.Index(["a", "b"])))

    def test_weather_column_names_are_strings(self):
        df = pd.DataFrame({c: [1.0, 2.0, 3.0] for c in vs.WVARS})
        w = vs.build_weather(df, df)
        for V in vs.VERSIONS:
            self.assertEqual(w[V]["columns"].dtype.kind, "U")
            vs.array_sha256(w[V]["columns"])


if __name__ == "__main__":
    unittest.main()
