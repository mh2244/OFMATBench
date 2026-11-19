# Harness

Planned scripts:
- `run.py`: loops over suites, tests and models; sends prompt + inputs; saves raw output to `results/`.
- `grade.py`: compares outputs to `ground_truth.txt`; writes scores per suite, model and run.
- `models.yaml`: which models to run, with provider and model ID.

API keys go in `.env` (never committed).
