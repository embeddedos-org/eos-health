"""Tests for estimate_vo2max in test_algorithms.py (run: python3 -m unittest verification/test_vo2max_model.py)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import test_algorithms as ta  # noqa: E402


def factor_ratio(age, reference_age=20):
    """Return the ratio of two ages' VO2max age factors, other inputs fixed.

    HR max depends on age, so the inputs below are chosen to hit the
    intensity clamp (exercise HR above HR max). That makes the age factor
    the only term that differs between the two estimates, so their ratio is
    the ratio of the age factors themselves.

    Args:
        age: Age in years whose age factor is being measured.
        reference_age: Age in years to compare against. Defaults to 20, the
            youngest age present in the ``age_factors`` table (factor 1.10).

    Returns:
        float: ``estimate_vo2max(age) / estimate_vo2max(reference_age)``.
        1.0 means both ages resolve to the same age factor.

    Example:
        >>> factor_ratio(19)          # under-20s share the age-20 factor
        1.0
        >>> factor_ratio(70)          # 0.65 / 1.10
        0.5909090909090909
    """
    def vo2(a):
        return ta.estimate_vo2max(hr_exercise=250, speed_kmh=5, hr_rest=60,
                                  age=a, is_male=True)
    return vo2(age) / vo2(reference_age)


class UnderTwentyAgeFactorTest(unittest.TestCase):
    """The C model (advanced_algorithms.c) uses factor 1.10 for every age under 25."""

    def test_age_19_uses_the_age_20_factor(self):
        self.assertAlmostEqual(factor_ratio(19), 1.0)

    def test_age_15_uses_the_age_20_factor(self):
        self.assertAlmostEqual(factor_ratio(15), 1.0)

    def test_age_65_and_over_still_use_0_65(self):
        self.assertAlmostEqual(factor_ratio(70), 0.65 / 1.10)


if __name__ == "__main__":
    unittest.main()
