"""End-to-end demo: score a batch of responses and check rater agreement.

Run from the repository root after installing (``pip install -e .``),
or with ``PYTHONPATH=src python examples/demo.py``.
"""

import json
from pathlib import Path

from rubric_eval import Rubric, cohens_kappa, load_records, percent_agreement, summarise

HERE = Path(__file__).parent


def main() -> None:
    rubric = Rubric.from_dict(json.loads((HERE / "rubric.json").read_text()))
    report = summarise(rubric, load_records(HERE / "records.csv"))
    print(f"Rubric: {report['rubric']}  ({report['count']} responses)")
    print(f"Mean total: {report['mean_total_percent']}%")
    for name, stats in report["per_criterion"].items():
        print(f"  {name}: mean {stats['mean']} (min {stats['min']}, max {stats['max']})")

    ratings = json.loads((HERE / "ratings.json").read_text())
    print(f"\nRater agreement: {percent_agreement(ratings['a'], ratings['b']):.0%}")
    print(f"Cohen's kappa:   {cohens_kappa(ratings['a'], ratings['b']):.3f}")


if __name__ == "__main__":
    main()
