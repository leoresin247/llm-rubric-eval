"""Command-line interface: ``python -m rubric_eval ...``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .agreement import cohens_kappa, krippendorff_alpha_nominal, percent_agreement
from .core import Rubric, score_response
from .report import load_records, summarise, write_report


def _load_rubric(path: str) -> Rubric:
    return Rubric.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))


def _cmd_score(args) -> int:
    rubric = _load_rubric(args.rubric)
    scores = json.loads(Path(args.scores).read_text(encoding="utf-8"))
    print(json.dumps(score_response(rubric, scores).to_dict(), indent=2))
    return 0


def _cmd_report(args) -> int:
    rubric = _load_rubric(args.rubric)
    report = summarise(rubric, load_records(args.records))
    if args.out:
        write_report(report, args.out)
        print(f"wrote {args.out} ({report['count']} records)")
    else:
        print(json.dumps(report, indent=2))
    return 0


def _cmd_agreement(args) -> int:
    data = json.loads(Path(args.ratings).read_text(encoding="utf-8"))
    if isinstance(data, dict) and "a" in data and "b" in data:
        a, b = data["a"], data["b"]
        out = {
            "percent_agreement": round(percent_agreement(a, b), 4),
            "cohens_kappa": round(cohens_kappa(a, b), 4),
        }
    elif isinstance(data, list):
        out = {"krippendorff_alpha_nominal": round(krippendorff_alpha_nominal(data), 4)}
    else:
        raise ValueError('ratings JSON must be {"a": [...], "b": [...]} or a list of per-item rating lists')
    print(json.dumps(out, indent=2))
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="rubric-eval",
        description="Score LLM responses against weighted rubrics and measure rater agreement.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("score", help="score one response")
    p.add_argument("--rubric", required=True, help="rubric JSON file")
    p.add_argument("--scores", required=True, help="scores JSON file")
    p.set_defaults(func=_cmd_score)

    p = sub.add_parser("report", help="summarise a CSV/JSON file of scored responses")
    p.add_argument("--rubric", required=True)
    p.add_argument("--records", required=True)
    p.add_argument("--out", help="write report to this .json/.csv file instead of stdout")
    p.set_defaults(func=_cmd_report)

    p = sub.add_parser("agreement", help="inter-rater agreement from a ratings JSON file")
    p.add_argument("--ratings", required=True)
    p.set_defaults(func=_cmd_agreement)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (ValueError, KeyError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
