# Harness

Planned scripts:
- `run.py`: loops over suites, cases and models; sends `suites/<suite>/prompt.txt` plus the files in
  `suites/<suite>/inputs/<case>/`; saves raw output to `results/`. Never reads `answers/` or `reference/`.
- `grade.py`: compares outputs to `suites/<suite>/answers/<case>.json`; writes scores per suite, model and run.
- `models.yaml`: which models to run, with provider and model ID.

API keys go in `.env` (never committed).
