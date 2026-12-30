import json
import tempfile
import unittest
from pathlib import Path

from rubric_eval import Criterion, Rubric, load_records, summarise, write_report
from rubric_eval.cli import main

RUBRIC = Rubric(
    "support-reply",
    [Criterion("accuracy", weight=2), Criterion("tone", weight=1)],
)
RECORDS = [
    {"id": "r1", "rater": "ada", "accuracy": 5, "tone": 5},
    {"id": "r2", "rater": "bola", "accuracy": 3, "tone": 4},
]


class TestReport(unittest.TestCase):
    def test_summarise(self):
        report = summarise(RUBRIC, RECORDS)
        self.assertEqual(report["count"], 2)
        self.assertEqual(report["max_total_percent"], 100.0)
        # r2: (0.6*2 + 0.8) / 3 = 66.67
        self.assertAlmostEqual(report["min_total_percent"], 66.67, places=2)
        self.assertEqual(report["per_criterion"]["accuracy"]["mean"], 4.0)

    def test_summarise_missing_criterion(self):
        with self.assertRaises(ValueError):
            summarise(RUBRIC, [{"id": "x", "accuracy": 4}])

    def test_csv_and_json_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            csv_path = tmp / "records.csv"
            csv_path.write_text(
                "id,rater,accuracy,tone\nr1,ada,5,5\nr2,bola,3,4\n",
                encoding="utf-8",
            )
            records = load_records(csv_path)
            report = summarise(RUBRIC, records)

            out_json = write_report(report, tmp / "report.json")
            loaded = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(loaded["count"], 2)

            out_csv = write_report(report, tmp / "report.csv")
            lines = out_csv.read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(lines[0], "id,rater,accuracy,tone,total_percent")
            self.assertEqual(len(lines), 3)


class TestCli(unittest.TestCase):
    def _write(self, tmp, name, data):
        path = Path(tmp) / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return str(path)

    def test_score_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            rubric = self._write(tmp, "rubric.json", RUBRIC.to_dict())
            scores = self._write(tmp, "scores.json", {"accuracy": 5, "tone": 5})
            self.assertEqual(main(["score", "--rubric", rubric, "--scores", scores]), 0)

    def test_agreement_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            ratings = self._write(
                tmp, "ratings.json", {"a": ["y", "n", "y"], "b": ["y", "n", "n"]}
            )
            self.assertEqual(main(["agreement", "--ratings", ratings]), 0)

    def test_bad_input_returns_1(self):
        with tempfile.TemporaryDirectory() as tmp:
            rubric = self._write(tmp, "rubric.json", RUBRIC.to_dict())
            scores = self._write(tmp, "scores.json", {"accuracy": 5})
            self.assertEqual(main(["score", "--rubric", rubric, "--scores", scores]), 1)


if __name__ == "__main__":
    unittest.main()
