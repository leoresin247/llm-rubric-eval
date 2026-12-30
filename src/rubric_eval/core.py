"""Core rubric scoring for LLM response evaluation.

A rubric is a set of weighted criteria, each scored on its own scale
(e.g. 1-5). ``score_response`` turns one set of criterion scores into a
normalised 0-100 result so responses scored against the same rubric can
be compared fairly.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, Mapping


@dataclass(frozen=True)
class Criterion:
    """One scored dimension of a rubric."""

    name: str
    weight: float = 1.0
    max_score: float = 5.0
    min_score: float = 0.0
    description: str = ""

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("criterion name must not be empty")
        if self.weight <= 0:
            raise ValueError(f"criterion {self.name!r}: weight must be positive")
        if self.max_score <= self.min_score:
            raise ValueError(
                f"criterion {self.name!r}: max_score must exceed min_score"
            )

    def normalise(self, score: float) -> float:
        """Return ``score`` as a fraction of this criterion's scale, 0-1."""
        if not self.min_score <= score <= self.max_score:
            raise ValueError(
                f"criterion {self.name!r}: score {score} outside "
                f"[{self.min_score}, {self.max_score}]"
            )
        return (score - self.min_score) / (self.max_score - self.min_score)


@dataclass(frozen=True)
class Rubric:
    """A named set of criteria used to evaluate model responses."""

    name: str
    criteria: tuple

    def __init__(self, name: str, criteria: Iterable[Criterion]):
        criteria = tuple(criteria)
        if not criteria:
            raise ValueError("a rubric needs at least one criterion")
        names = [c.name for c in criteria]
        if len(set(names)) != len(names):
            raise ValueError(f"duplicate criterion names: {names}")
        object.__setattr__(self, "name", name)
        object.__setattr__(self, "criteria", criteria)

    @property
    def total_weight(self) -> float:
        return sum(c.weight for c in self.criteria)

    def criterion(self, name: str) -> Criterion:
        for c in self.criteria:
            if c.name == name:
                return c
        raise KeyError(f"no criterion named {name!r}")

    @classmethod
    def from_dict(cls, data: Mapping) -> "Rubric":
        return cls(
            name=data["name"],
            criteria=[Criterion(**c) for c in data["criteria"]],
        )

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "criteria": [
                {
                    "name": c.name,
                    "weight": c.weight,
                    "max_score": c.max_score,
                    "min_score": c.min_score,
                    "description": c.description,
                }
                for c in self.criteria
            ],
        }


@dataclass
class EvaluationResult:
    """The scored outcome for one response."""

    rubric_name: str
    scores: Dict[str, float]
    normalised: Dict[str, float] = field(default_factory=dict)
    total_percent: float = 0.0

    def to_dict(self) -> dict:
        return {
            "rubric": self.rubric_name,
            "scores": dict(self.scores),
            "normalised": dict(self.normalised),
            "total_percent": round(self.total_percent, 2),
        }


def score_response(rubric: Rubric, scores: Mapping[str, float]) -> EvaluationResult:
    """Score one response against ``rubric``.

    Every criterion must be scored exactly once; missing or unknown
    criteria raise ``ValueError`` rather than silently skewing the total.
    """
    expected = {c.name for c in rubric.criteria}
    provided = set(scores)
    missing = expected - provided
    unknown = provided - expected
    if missing:
        raise ValueError(f"missing scores for criteria: {sorted(missing)}")
    if unknown:
        raise ValueError(f"scores for unknown criteria: {sorted(unknown)}")

    normalised = {c.name: c.normalise(float(scores[c.name])) for c in rubric.criteria}
    weighted = sum(
        normalised[c.name] * c.weight for c in rubric.criteria
    ) / rubric.total_weight
    return EvaluationResult(
        rubric_name=rubric.name,
        scores={k: float(v) for k, v in scores.items()},
        normalised=normalised,
        total_percent=weighted * 100.0,
    )
