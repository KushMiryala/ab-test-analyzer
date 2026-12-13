import unittest

from abtest.experiment import analyze, power_check
from abtest.readout import readout
from abtest.stats import norm_cdf, norm_ppf, required_sample_size, two_proportion_ztest


class StatsTests(unittest.TestCase):
    def test_norm_cdf_ppf_roundtrip(self):
        self.assertAlmostEqual(norm_cdf(0), 0.5)
        self.assertAlmostEqual(norm_cdf(1.96), 0.975, places=3)
        self.assertAlmostEqual(norm_ppf(0.975), 1.959964, places=4)
        self.assertAlmostEqual(norm_cdf(norm_ppf(0.8)), 0.8, places=6)

    def test_ztest_known_value(self):
        # 100/1000 vs 150/1000: pooled se, z = 0.05/sqrt(0.125*0.875*0.002)
        out = two_proportion_ztest(100, 1000, 150, 1000)
        self.assertAlmostEqual(out["z"], 3.3806, places=3)
        self.assertLess(out["p_value"], 0.001)

    def test_ztest_identical_arms(self):
        self.assertEqual(two_proportion_ztest(50, 100, 50, 100)["p_value"], 1.0)

    def test_sample_size_decreases_with_bigger_mde(self):
        small = required_sample_size(0.10, 0.05)
        large = required_sample_size(0.10, 0.20)
        self.assertGreater(small, large)
        self.assertGreater(small, 1000)


class ExperimentTests(unittest.TestCase):
    def test_significant_result(self):
        r = analyze(5000, 500, 5000, 610)
        self.assertTrue(r["significant"])
        self.assertAlmostEqual(r["relative_uplift"], 0.22, places=2)
        self.assertGreater(r["diff_ci"][0], 0)

    def test_underpowered_result_gets_power_check(self):
        r = analyze(200, 20, 200, 26)
        self.assertFalse(r["significant"])
        p = power_check(r, 200, 0.2)
        self.assertGreater(p["needed_per_arm"], p["have_per_arm"])
        self.assertGreater(p["shortfall"], 0)

    def test_validation(self):
        with self.assertRaises(ValueError):
            analyze(0, 0, 100, 10)
        with self.assertRaises(ValueError):
            analyze(100, 101, 100, 10)


class ReadoutTests(unittest.TestCase):
    def test_significant_readout_says_ship(self):
        text = readout(analyze(5000, 500, 5000, 610))
        self.assertIn("ship B", text)
        self.assertIn("10.0%", text)

    def test_nonsignificant_readout_warns(self):
        r = analyze(200, 20, 200, 26)
        text = readout(r, power_check(r, 200, 0.2))
        self.assertIn("Not significant", text)
        self.assertIn("keep the test running", text)


if __name__ == "__main__":
    unittest.main()
