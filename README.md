# OFMATBench

[![checks](https://github.com/mh2244/OFMATBench/actions/workflows/checks.yml/badge.svg)](https://github.com/mh2244/OFMATBench/actions/workflows/checks.yml)

**Ontario Family Medicine Administrative Tasks Benchmark**

OFMATBench tests whether AI models can handle front-desk and administrative work in an Ontario
family medicine clinic: listening to voicemails, filing incoming documents, deciding who may receive
health records, filling in lab requisitions and booking appointments.

All patients, staff, clinics and organizations are fictional. Where a task depends on a rule (the records
policy, the lab requisition's insured-test criteria, the booking rules), the rule is given in the prompt, so the
benchmark tests whether a model can *apply* it, not recall it.

## Test suites (v1.0)

Five suites of 20 cases each: 2 `dev` cases for debugging the harness and 18 `test` cases for
reported results (90 test cases in total).

| Suite | Task | Model input | Answer |
|---|---|---|---|
| `voicemail` | Understand a patient voicemail | Audio recording (MP3) only | Intents, caller, patient, date of birth, callback number, medications, priority (`ROUTINE`/`ESCALATE`) |
| `documents` | File an incoming document to the right patient | Scanned page or photo of a handwritten form | Patient ID, document type, flags |
| `authorization` | Decide whether to release health records (simplified PHIPA policy) | Filled IPC / Ontario Health atHome forms (typed or handwritten), messages, chart extract | Decision and supporting policy clauses |
| `forms` | Complete an Ontario Laboratory Requisition (4422-84) | Chart extract and physician's order | Field values, including OHIP insured/uninsured choices |
| `scheduling` | Book the earliest valid appointment | Patient request and clinic schedule (JSON) | Slot ID, `NO_SLOT` or `INSUFFICIENT_INFO` |

Real Ontario templates are used where possible: the IPC PHIPA access request form, the Ontario Health
atHome authorization form, the Ontario Laboratory Requisition, the PHQ-9 / GAD-7 and the MedsCheck record.
Each case's author and reviewer are listed in `suites/manifest.csv`.

## Hard split (v1.1)

After v1.0, documents and scheduling were near ceiling for every model. A **hard split** adds 10 cases per suite
(V21–V30, D21–D30, A21–A30, R21–R30, S21–S30) to the same suites, with `suggested_split = hard` and the same prompts
and grading. It is run and reported separately (`python harness/run.py --split hard`, results in
`results/summary_hard/`). Progress and rules: `planning/hard_set_tracker.md`.

## Repository layout

| Folder | Contents |
|---|---|
| `suites/` | **The benchmark.** Generated from `cases/`; do not edit by hand. See `suites/README.md` |
| `cases/` | Source of every case: case data, prompts, recordings, handwritten photos, build tools, review files and `case_manifest.csv` (status, author, reviewer, comments) |
| `data/patients/` | Fictional patient roster (36 patients) and chart rendering |
| `data/templates/` | Blank forms used to build cases |
| `references/` | Policy documents the rules were based on (see `SOURCES.md`) |
| `harness/` | Scripts that call models and grade answers |
| `results/` | Raw model outputs and scores, one file per run |
| `planning/` | Decision log and planning history |
| `paper/` | Write-up |

## Rebuilding the benchmark

```bash
pip install pypdf reportlab pypdfium2 pdfplumber Pillow   # ffmpeg must also be installed
cd cases && python tools/build_cases.py --templates ../data/templates && cd ..
python cases/tools/release.py
```

`build_cases.py` renders the case inputs and review files from `cases/case_data/*.json`;
`release.py` writes `suites/` from every case marked `FINAL` in `cases/case_manifest.csv`.
After the benchmark is frozen (tag `v1.0`), cases and prompts are not changed in response to model results.

## Reproducing the results

```bash
pip install -r harness/requirements.txt
python harness/reproduce.py              # add --website to also render the site (needs Quarto and R)
```

`reproduce.py` regenerates every result table and figure from the saved responses in `results/raw/`:
grading, summaries with uncertainty, secondary metrics, and the analyses added after the results
(`harness/POSTHOC.md`). It makes no model calls and needs no API key. All steps use fixed seeds; at the end it
reports whether any data file differs from the saved version. The same check runs on GitHub for every push
and pull request (`.github/workflows/checks.yml`), together with the self-test and the code-style check.

## Code style

Python follows `ruff.toml` (`ruff format .` and `ruff check .`). The website's R code follows the tidyverse style,
checked with `styler::style_dir("website")` and `lintr`.

## Rules

- Never commit API keys. Put them in `.env` (already in `.gitignore`).
- Keep the repository **private** until the benchmark is finished, to prevent answer leakage.
- Do not upload or paste any benchmark file (roster, cases, prompts, answer keys) into a chatbot app
  (ChatGPT, Gemini, Claude, etc.). Models see cases only through the API, run by the harness, with tools
  and web search off.
- A model receives only `suites/<suite>/prompt.txt` and the files in `suites/<suite>/inputs/<case>/`.
  `answers/` and `reference/` are never sent.
- The roster's "Edge cases" tab and "Admin notes" column contain answers. Never send them to a model.
- Do not use a model being evaluated to write or check answer keys.

## Use of AI

Case drafts, build scripts and documentation were produced with help from Claude (Anthropic). Every case was
then edited and reviewed by a team member (see the `author` and `reviewer` columns). Results for Claude
models should be read with this in mind.
