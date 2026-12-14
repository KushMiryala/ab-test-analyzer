import unittest

from abtest.multiple import (CORRECTIONS, analyze_variants, benjamini_hochberg,
                             bonferroni, variants_readout)


class CorrectionTests(unittest.TestCase):
    def test_bonferroni_divides_alpha(self):
        p = [0.01, 0.02, 0.04]
        self.assertEqual(bonferroni(p, 0.05), [True, False, False])

    def test_bh_more_powerful_than_bonferroni(self):
        p = [0.01, 0.02, 0.04]
        self.assertEqual(benjamini_hochberg(p, 0.05), [True, True, True])
        self.assertEqual(bonferroni(p, 0.05), [True, False, False])

    def test_bh_none_significant(self):
        self.assertEqual(benjamini_hochberg([0.2, 0.5, 0.9]), [False, False, False])

    def test_bh_all_significant(self):
        self.assertEqual(benjamini_hochberg([0.001, 0.002, 0.003]), [True, True, True])

    def test_bh_preserves_input_order(self):
        p = [0.04, 0.01, 0.02]
        self.assertEqual(benjamini_hochberg(p, 0.05), [True, True, True])


class VariantsTests(unittest.TestCase):
    def test_correction_changes_verdict(self):
        control = (3000, 300)
        variants = {
            "weak": (3000, 345),    # marginal, should not survive correction
            "strong": (3000, 390),  # clear winner
        }
        report = analyze_variants(control, variants, correction="bonferroni")
        weak, strong = report["variants"]["weak"], report["variants"]["strong"]
        self.assertTrue(strong["significant_corrected"])
        self.assertFalse(weak["significant_corrected"])
        self.assertEqual(report["control_rate"], 0.1)

    def test_readout_names_winner_and_flips(self):
        report = analyze_variants((3000, 300), {"strong": (3000, 390), "weak": (3000, 345)},
                                  correction="bonferroni")
        text = variants_readout(report)
        self.assertIn("Ship: strong", text)
        self.assertIn("weak", text)


if __name__ == "__main__":
    unittest.main()
