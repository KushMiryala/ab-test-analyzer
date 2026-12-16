import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout

from abtest.cli import main
from abtest.readout import sequential_readout
from abtest.sequential import check_sequential


class SequentialTests(unittest.TestCase):
    def test_nominal_significance_does_not_cross_adjusted_boundary(self):
        for look in (1, 3, 5):
            with self.subTest(look=look):
                r = check_sequential(1000, 100, 1000, 130, 0.05, 5, look)
                self.assertGreater(r["nominal_p_value"], 0.01)
                self.assertLess(r["nominal_p_value"], 0.05)
                self.assertEqual(r["per_look_alpha"], 0.01)
                self.assertFalse(r["stop"])
                self.assertIsNone(r["winner"])
                self.assertEqual(r["final_look"], look == 5)

    def test_single_look_uses_full_alpha(self):
        r = check_sequential(1000, 100, 1000, 130, 0.05, 1, 1)
        self.assertTrue(r["stop"])
        self.assertEqual(r["winner"], "B")

    def test_strong_effect_can_cross_in_either_direction(self):
        self.assertEqual(check_sequential(1000, 100, 1000, 150, 0.05, 5, 1)["winner"], "B")
        self.assertEqual(check_sequential(1000, 150, 1000, 100, 0.05, 5, 1)["winner"], "A")

    def test_sparse_counts_are_not_decisive(self):
        for args in ((100, 1, 100, 0), (100, 100, 100, 100), (6, 3, 1000, 500)):
            r = check_sequential(*args, 0.05, 5, 5)
            self.assertIsNone(r["nominal_p_value"])
            self.assertFalse(r["stop"])
            self.assertIn("too sparse", sequential_readout(r))

    def test_invalid_parameters(self):
        for args in ((0, 0, 100, 10, 0.05, 5, 1), (100, 101, 100, 10, 0.05, 5, 1),
                     (100, 1, 100, 10, float('nan'), 5, 1), (100, 1, 100, 10, 0.05, 5, 6)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                check_sequential(*args)

    def test_cli_json_and_readout(self):
        counts = "--a-visitors 1000 --a-conversions 100 --b-visitors 1000 --b-conversions 150".split()
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(counts + "--looks 5 --look 1 --json".split()), 0)
        self.assertTrue(json.loads(out.getvalue())["sequential"]["stop"])
        final = check_sequential(1000, 100, 1000, 130, 0.05, 5, 5)
        self.assertIn("Do not add an unplanned look", sequential_readout(final))

    def test_cli_rejects_partial_invalid_and_mixed_flags(self):
        counts = "--a-visitors 1000 --a-conversions 100 --b-visitors 1000 --b-conversions 150".split()
        for flags in ("--look 0", "--looks 5 --look 0", "--looks 5 --look 1 --control 1000:100"):
            with self.subTest(flags=flags), redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc:
                main(counts + flags.split())
            self.assertEqual(exc.exception.code, 2)
