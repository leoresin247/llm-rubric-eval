"""Loading evaluation records and summarising them into reports.

Records are plain dicts, one per scored response, e.g.::

    {"id": "resp-1", "rater": "ada", "accuracy": 4, "tone": 5}

Criterion columns are matched against the rubric; other columns are
kept as metadata.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from statistics import mean
from typing import Dict, Iterable, List, Mapping, Union

from .core import Rubric, score_response

PathLike = Union[str, Path]


def load_records(path: PathLike) -> List[dict]:
    """Load evaluation records from a ``.csv`` or ``.json`` file."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError("JSON input must be a list of records")
        return data
    if suffix == ".csv":
        with path.open(newline="", encoding="utf-8") as fh:
            return list(csv.DictReader(fh))
    raise ValueError(f"unsupported file type {suffix!r}; use .csv or .json")


def summarise(rubric: Rubric, records: Iterable[Mapping]) -> dict:
    """Score every record and aggregate per-criterion and overall stats."""
    records = list(records)
    if not records:
        raise ValueError("no records to summarise")

    results = []
    for record in records:
        scores = {}
        for criterion in rubric.criteria:
            if criterion.name not in record:
                raise ValueError(
                    f"record {record.get('id', '?')!r} is missing "
                    f"criterion {criterion.name!r}"
                )
            scores[criterion.name] = float(record[criterion.name])
        result = score_response(rubric, scores)
        results.append(
            {
                "id": record.get("id"),
                "rater": record.get("rater"),
                **result.to_dict(),
            }
        )

    per_criterion: Dict[str, dict] = {}
    for criterion in rubric.criteria:
        values = [r["scores"][criterion.name] for r in results]
        per_criterion[criterion.name] = {
            "mean": round(mean(values), 3),
            "min": min(values),
            "max": max(values),
            "count": len(values),
        }

    totals = [r["total_percent"] for r in results]
    return {
        "rubric": rubric.name,
        "count": len(results),
        "mean_total_percent": round(mean(totals), 2),
        "min_total_percent": round(min(totals), 2),
        "max_total_percent": round(max(totals), 2),
        "per_criterion": per_criterion,
        "results": results,
    }


def write_report(report: Mapping, path: PathLike) -> Path:
    """Write a summary report as JSON (``.json``) or flat CSV (``.csv``)."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".json":
        path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        return path
    if suffix == ".csv":
        results = report["results"]
        criteria = list(report["per_criterion"])
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["id", "rater", *criteria, "total_percent"])
            for r in results:
                writer.writerow(
                    [r.get("id"), r.get("rater")]
                    + [r["scores"][c] for c in criteria]
                    + [r["total_percent"]]
                )
        return path
    raise ValueError(f"unsupported file type {suffix!r}; use .csv or .json")
