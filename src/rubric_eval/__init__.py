"""rubric_eval: weighted rubric scoring and rater-agreement tools
for evaluating LLM responses."""

from .agreement import (
    cohens_kappa,
    krippendorff_alpha_nominal,
    mean_absolute_difference,
    percent_agreement,
)
from .core import Criterion, EvaluationResult, Rubric, score_response
from .report import load_records, summarise, write_report

__version__ = "0.1.0"

__all__ = [
    "Criterion",
    "EvaluationResult",
    "Rubric",
    "score_response",
    "percent_agreement",
    "cohens_kappa",
    "krippendorff_alpha_nominal",
    "mean_absolute_difference",
    "load_records",
    "summarise",
    "write_report",
    "__version__",
]
