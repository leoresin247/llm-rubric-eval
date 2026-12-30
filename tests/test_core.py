import unittest

from rubric_eval import Criterion, Rubric, score_response


def make_rubric():
    return Rubric(
        "support-reply",
        [
            Criterion("accuracy", weight=2, max_score=5),
            Criterion("tone", weight=1, max_score=5),
            Criterion("brevity", weight=1, max_score=10),
        ],
    )


class TestScoring(unittest.TestCase):
    def test_perfect_score_is_100(self):
        result = score_response(make_rubric(), {"accuracy": 5, "tone": 5, "brevity": 10})
        self.assertEqual(result.total_percent, 100.0)

    def test_weighted_total(self):
        # accuracy 4/5=0.8 (w2), tone 5/5=1.0 (w1), brevity 5/10=0.5 (w1)
        # (1.6 + 1.0 + 0.5) / 4 = 0.775
        result = score_response(make_rubric(), {"accuracy": 4, "tone": 5, "brevity": 5})
        self.assertAlmostEqual(result.total_percent, 77.5)

    def test_min_score_offset(self):
        rubric = Rubric("r", [Criterion("quality", min_score=1, max_score=5)])
        self.assertEqual(score_response(rubric, {"quality": 1}).total_percent, 0.0)
        self.assertEqual(score_response(rubric, {"quality": 3}).total_percent, 50.0)

    def test_missing_criterion_rejected(self):
        with self.assertRaises(ValueError):
            score_response(make_rubric(), {"accuracy": 4, "tone": 5})

    def test_unknown_criterion_rejected(self):
        with self.assertRaises(ValueError):
            score_response(
                make_rubric(),
                {"accuracy": 4, "tone": 5, "brevity": 5, "speed": 3},
            )

    def test_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            score_response(make_rubric(), {"accuracy": 6, "tone": 5, "brevity": 5})

    def test_invalid_criterion(self):
        with self.assertRaises(ValueError):
            Criterion("x", weight=0)
        with self.assertRaises(ValueError):
            Criterion("x", min_score=5, max_score=5)

    def test_duplicate_criteria_rejected(self):
        with self.assertRaises(ValueError):
            Rubric("r", [Criterion("a"), Criterion("a")])

    def test_rubric_dict_round_trip(self):
        rubric = make_rubric()
        clone = Rubric.from_dict(rubric.to_dict())
        self.assertEqual(clone.name, rubric.name)
        self.assertEqual([c.name for c in clone.criteria], ["accuracy", "tone", "brevity"])
        self.assertEqual(clone.total_weight, 4)


if __name__ == "__main__":
    unittest.main()
