"""Inter-rater agreement statistics for human evaluation panels.

When several people score the same model responses, raw agreement is not
enough: raters agree by chance too. These helpers implement the standard
chance-corrected measures used in annotation quality work.
"""

from __future__ import annotations

from collections import Counter
from typing import Hashable, List, Sequence


def _check_pair(a: Sequence, b: Sequence) -> None:
    if len(a) != len(b):
        raise ValueError("rating sequences must have the same length")
    if len(a) == 0:
        raise ValueError("rating sequences must not be empty")


def percent_agreement(a: Sequence, b: Sequence) -> float:
    """Fraction of items where two raters gave the same rating (0-1)."""
    _check_pair(a, b)
    return sum(1 for x, y in zip(a, b) if x == y) / len(a)


def cohens_kappa(a: Sequence[Hashable], b: Sequence[Hashable]) -> float:
    """Cohen's kappa for two raters assigning categorical labels.

    Returns 1.0 for perfect agreement, 0.0 for chance-level agreement,
    and negative values for worse-than-chance agreement. When both
    raters use a single identical label throughout, kappa is defined
    here as 1.0 (agreement is perfect and chance correction is moot).
    """
    _check_pair(a, b)
    n = len(a)
    observed = percent_agreement(a, b)
    counts_a = Counter(a)
    counts_b = Counter(b)
    labels = set(counts_a) | set(counts_b)
    expected = sum(
        (counts_a[label] / n) * (counts_b[label] / n) for label in labels
    )
    if expected == 1.0:
        return 1.0
    return (observed - expected) / (1.0 - expected)


def krippendorff_alpha_nominal(units: Sequence[Sequence[Hashable]]) -> float:
    """Krippendorff's alpha (nominal) for two or more raters.

    ``units`` is one sequence of ratings per item; items rated by fewer
    than two raters are ignored, and ``None`` marks a missing rating.
    """
    coincidence: Counter = Counter()
    totals: Counter = Counter()
    pairable = 0
    for unit in units:
        ratings = [r for r in unit if r is not None]
        m = len(ratings)
        if m < 2:
            continue
        pairable += m
        for i, x in enumerate(ratings):
            totals[x] += 1
            for j, y in enumerate(ratings):
                if i != j:
                    coincidence[(x, y)] += 1.0 / (m - 1)
    if pairable == 0:
        raise ValueError("no item has at least two ratings")

    observed_disagreement = sum(
        count for (x, y), count in coincidence.items() if x != y
    ) / pairable
    n = sum(totals.values())
    expected_disagreement = (
        sum(
            totals[x] * totals[y]
            for x in totals
            for y in totals
            if x != y
        )
        / (n * (n - 1))
    )
    if expected_disagreement == 0:
        return 1.0
    return 1.0 - observed_disagreement / expected_disagreement


def mean_absolute_difference(a: Sequence[float], b: Sequence[float]) -> float:
    """Mean absolute gap between two raters' numeric scores."""
    _check_pair(a, b)
    return sum(abs(float(x) - float(y)) for x, y in zip(a, b)) / len(a)
