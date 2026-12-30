# Contributing

Thanks for your interest in improving llm-rubric-eval.

## Getting started

```bash
git clone https://github.com/noemotionloss/llm-rubric-eval.git
cd llm-rubric-eval
python -m venv .venv && source .venv/bin/activate
pip install -e .
```

## Running the tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Please add tests for any behaviour you change, and make sure the full
suite passes before opening a pull request.

## Guidelines

- Keep the library dependency-free (Python standard library only).
- Prefer small, focused pull requests with a clear description.
- Update `CHANGELOG.md` under an "Unreleased" heading.
- Be kind and constructive in issues and reviews.

## Reporting bugs

Open an issue with the rubric/records you used (or a minimal example),
what you expected, and what actually happened.
