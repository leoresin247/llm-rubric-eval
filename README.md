# llm-rubric-eval

A small, dependency-free Python toolkit for evaluating LLM responses
against weighted rubrics — and for checking whether the humans doing
the scoring actually agree with each other.

Built from practical AI-evaluation work: when you score model outputs
by hand (accuracy, tone, brevity, safety, …), you need three things
that spreadsheets make painful:

1. **Consistent scoring** — every response judged on the same criteria,
   weights, and scales, with missing or out-of-range scores rejected
   instead of silently skewing averages.
2. **Comparable totals** — criteria on different scales (1-5, 0-10)
   normalised into one weighted 0-100 score per response.
3. **Rater quality** — chance-corrected agreement statistics
   (Cohen's kappa, Krippendorff's alpha) so you can tell whether two
   raters genuinely agree or are just guessing alike.

## Install

```bash
pip install -e .          # from a clone of this repo
# or, without installing:
PYTHONPATH=src python -m rubric_eval --help
```

Requires Python 3.9+. No third-party dependencies.

## Quick start

```python
from rubric_eval import Criterion, Rubric, score_response, cohens_kappa

rubric = Rubric(
    "support-reply",
    [
        Criterion("accuracy", weight=2, max_score=5),
        Criterion("tone", weight=1, max_score=5),
        Criterion("brevity", weight=1, max_score=10),
    ],
)

result = score_response(rubric, {"accuracy": 4, "tone": 5, "brevity": 5})
print(result.total_percent)   # 77.5

# Do two raters agree beyond chance?
kappa = cohens_kappa(
    ["good", "bad", "ok", "good"],
    ["good", "bad", "good", "good"],
)
print(round(kappa, 3))
```

## Batch reports

Score a whole CSV/JSON file of rated responses and get per-criterion
and overall statistics:

```bash
rubric-eval report \
  --rubric examples/rubric.json \
  --records examples/records.csv \
  --out report.json
```

Records are one row per response, with a column per criterion:

```csv
id,rater,accuracy,tone,brevity
resp-001,ada,5,4,8
resp-002,ada,3,4,6
```

## Command line

```bash
rubric-eval score     --rubric rubric.json --scores scores.json
rubric-eval report    --rubric rubric.json --records records.csv [--out report.json|report.csv]
rubric-eval agreement --ratings ratings.json
```

The agreement command accepts either two raters
(`{"a": [...], "b": [...]}` → percent agreement + Cohen's kappa) or a
list of per-item rating lists (→ Krippendorff's alpha, nominal, with
`null` for missing ratings).

## Examples

```bash
PYTHONPATH=src python examples/demo.py
```

```
Rubric: support-reply  (4 responses)
Mean total: 71.25%
  accuracy: mean 3.5 (min 2.0, max 5.0)
  tone: mean 4.0 (min 3.0, max 5.0)
  brevity: mean 6.5 (min 5.0, max 8.0)

Rater agreement: 75%
Cohen's kappa:   0.600
```

## Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Status

Early stage (0.1.0). The API is small on purpose; issues and pull
requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — see [LICENSE](LICENSE).
