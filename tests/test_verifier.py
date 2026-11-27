import unittest

from problems import REGISTRY
from verifier.core import verify

P = REGISTRY["merge_intervals"]


class VerifierTests(unittest.TestCase):
    def test_accepts_different_correct_implementations(self):
        for name in ("correct_sort", "correct_alt"):
            with self.subTest(name=name):
                self.assertTrue(verify(f"candidates/{name}.py", P, seed=1).passed)

    def test_rejects_bad_implementations(self):
        for name in ("bug_touching", "slow_quadratic", "hardcoded", "mutates_input"):
            with self.subTest(name=name):
                report = verify(f"candidates/{name}.py", P, seed=1)
                self.assertFalse(report.passed)
                self.assertTrue(report.reasons)

    def test_hardcoded_fails_on_every_seed(self):
        for seed in (2, 3, 4):
            with self.subTest(seed=seed):
                self.assertFalse(verify("candidates/hardcoded.py", P, seed=seed).passed)


if __name__ == "__main__":
    unittest.main()
