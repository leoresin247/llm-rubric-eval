# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and versions follow [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-12-30

### Added
- Weighted rubric scoring (`Criterion`, `Rubric`, `score_response`)
  with normalised 0-100 totals and strict validation of missing,
  unknown, and out-of-range scores.
- Inter-rater agreement: percent agreement, Cohen's kappa,
  Krippendorff's alpha (nominal, missing ratings supported), and
  mean absolute difference.
- CSV/JSON record loading, batch summaries, and JSON/CSV reports.
- Command-line interface: `rubric-eval score|report|agreement`.
- Examples and a unit-test suite.
