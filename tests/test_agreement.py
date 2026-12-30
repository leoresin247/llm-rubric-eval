import unittest

from rubric_eval import (
    cohens_kappa,
    krippendorff_alpha_nominal,
    mean_absolute_difference,
    percent_agreement,
)


class TestAgreement(unittest.TestCase):
    def test_percent_agreement(self):
        self.assertEqual(percent_agreement([1, 2, 3], [1, 9, 3]), 2 / 3)

    def test_kappa_perfect(self):
        labels = ["good", "bad", "good", "ok"]
        self.assertEqual(cohens_kappa(labels, labels), 1.0)

    def test_kappa_known_value(self):
        # Classic textbook example: 20 items, agreement 14/20,
        # marginals give expected agreement 0.5 -> kappa = 0.4
        a = ["yes"] * 10 + ["no"] * 10
        b = ["yes"] * 7 + ["no"] * 3 + ["yes"] * 3 + ["no"] * 7
        self.assertAlmostEqual(cohens_kappa(a, b), 0.4)

    def test_kappa_single_label(self):
        self.assertEqual(cohens_kappa(["yes"] * 5, ["yes"] * 5), 1.0)

    def test_kappa_length_mismatch(self):
        with self.assertRaises(ValueError):
            cohens_kappa([1, 2], [1])

    def test_alpha_perfect(self):
        units = [["a", "a", "a"], ["b", "b"], ["a", "a"]]
        self.assertEqual(krippendorff_alpha_nominal(units), 1.0)

    def test_alpha_with_missing_ratings(self):
        units = [["a", "a", None], ["b", None, "b"], ["a"]]
        self.assertEqual(krippendorff_alpha_nominal(units), 1.0)

    def test_alpha_disagreement_below_one(self):
        units = [["a", "b"], ["a", "b"], ["b", "a"], ["b", "a"]]
        self.assertLess(krippendorff_alpha_nominal(units), 0)

    def test_alpha_no_pairable_items(self):
        with self.assertRaises(ValueError):
            krippendorff_alpha_nominal([["a"], [None, "b"]])

    def test_mean_absolute_difference(self):
        self.assertEqual(mean_absolute_difference([1, 5, 3], [2, 5, 1]), 1.0)


if __name__ == "__main__":
    unittest.main()
