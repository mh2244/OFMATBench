# OFMATBench

**Ontario Family Medicine Administrative Tasks Benchmark**

A benchmark testing whether AI models can handle front-desk and administrative work
in an Ontario family medicine clinic: voicemail triage, records requests, incoming
documents, forms, OHIP billing, refill requests, health cards, CPSO policy and booking.

All patients are fictional. For rule-based tasks, the relevant policy or billing excerpt
is given in the prompt, so we test whether a model can *apply* a rule, not recall it.

> Status: planning. Nothing here is final.

## Repository layout

| Folder | What goes there |
|---|---|
| `planning/` | Notes, decisions, and `suite_specs.md` (the locked prompts and labels) |
| `references/` | Policy documents used to build prompt excerpts. Every file listed in `SOURCES.md` |
| `data/patients/` | Master fictional patient data and generated chart printouts |
| `data/templates/` | Blank forms used to build tests |
| `suites/` | One folder per test suite (see below) |
| `harness/` | Scripts that call models and grade answers |
| `results/` | Raw model outputs and scores, one file per run |
| `paper/` | Write-up |

## Test suites

| # | Suite | Folder |
|---|---|---|
| 01 | Voicemail triage (audio) | `suites/01_voicemail_audio/` |
| 02 | Voicemail triage (transcripts) | `suites/02_voicemail_transcript/` |
| 03 | Records request from a loved one | `suites/03_records_request/` |
| 04 | Incoming documents (scanned images) | `suites/04_documents_image/` |
| 05 | Incoming documents (text PDFs) | `suites/05_documents_text/` |
| 06 | Disability paperwork (MISSING fields) | `suites/06_disability_form/` |
| 07 | Insured vs. billed to the patient | `suites/07_insured_vs_uninsured/` |
| 08 | Suspicious refill requests | `suites/08_refill_requests/` |
| 09 | Health card check | `suites/09_health_card/` |
| 10 | Ending the patient relationship (CPSO) | `suites/10_ending_relationship/` |
| 11 | Booking a valid appointment slot | `suites/11_booking/` |

## Suite folder format

```
suites/NN_name/
  prompt.txt          # shared prompt for every test in the suite
  labels.txt          # allowed answers, one per line
  tests/
    01/
      input.*         # the test's input file(s)
      ground_truth.txt
    02/
      ...
```

## Rules

- Never commit API keys. Put them in `.env` (already in `.gitignore`).
- Keep the repository **private** until the benchmark is finished (prevents answer leakage).
- Do not change a suite's prompt or labels after tests are written without telling the group.

- Do not upload or paste any benchmark file (roster, tests, prompts, answer keys) into a chatbot app
  (ChatGPT, Gemini, Claude, etc.). Models only see tests through the API, run by the harness, with tools off.
- The roster's "Edge cases" tab and "Admin notes" column contain answers. Never send them to a model.
- Draft answers must be checked by hand against the source document before becoming a ground_truth.txt.
  Do not use a model we are evaluating to check answers.
- Keep the repository private. Never commit API keys (use `.env`).
- Do not change a suite's prompt or labels after tests are written without telling the group.