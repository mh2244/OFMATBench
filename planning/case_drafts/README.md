# Case drafts (100 = 5 suites x 20)

**Status: DRAFT.** Every case, prompt and expected answer here is a first draft for the group to edit,
cut and review. Nothing becomes ground truth until a person other than its author has checked it.

## Files

| File | Contents |
|---|---|
| `1_voicemail.md` | Draft prompt with a DRAFT escalation protocol, 20 voicemail scripts to record |
| `2_documents.md` | Draft prompt, the patient list, 20 incoming documents built from the roster |
| `3_authorization.md` | Draft prompt with a fictional clinic records policy (clauses R0-R9), 20 requests |
| `4_forms.md` | Draft prompt with field rules, 20 chart summaries |
| `5_scheduling.md` | Draft prompt with booking rules, 20 requests |
| `schedule.json` | The static schedule every scheduling case uses (Dec 1-4, 2026, 3 physicians) |
| `requests.json` | Scheduling requests plus hidden constraints for the checker |
| `check_schedule.py` | Enumeration baseline: computes the scheduling answer key, and can check model answers |
| `case_manifest.csv` | One row per case: suite, family, patients used, suggested split, coverage, expected answer |

Each case lists: **model input**, **expected answer (hidden)**, coverage, and sometimes a **review note**.
Review notes flag decisions the group needs to make or things that need checking (about 40 in total).

## Before using any case

1. **Pick 10 per suite** (2 dev + 8 test, per the plan) and drop or rewrite the rest. Prefer coverage
   of different boundary conditions over filling every label.
2. **Splits:** `case_manifest.csv` marks 10 suggested dev cases whose patients appear in no other case.
   When choosing test cases, use the `patients` column: a patient (or name) used in a dev case must not
   appear in any test case, in any suite. Linked cases share a `family_id` and must stay in the same split.
3. **Review every expected answer** against the source (protocol, policy, rules). Fill in `author` and
   `reviewer` in the manifest.
4. **Voicemail priority labels need a clinician-reviewed protocol** (plan, Day 2). If none is available,
   drop the `priority` field and keep intents and details only.
5. **The records policy is fictional and simplifies PHIPA.** Check it against PHIPA/IPC guidance and say so
   in the paper. Several cases flag where the simplification matters.
6. **Scheduling answers come from the checker.** If you change a request or the schedule, update the
   constraints in `requests.json` and re-run `python check_schedule.py schedule.json requests.json`.
7. **Split inputs from answers** before freezing: each test folder gets its input file(s) and a separate
   `ground_truth.txt` / `.json`. Review notes stay out of anything sent to a model.

## Notes

- Voicemail scripts are 21-55 words. Spoken naturally with a greeting, pauses and "um"s, most land around
  15-30 seconds; pad the short ones (V08, V11, V12, V19) if you want 20-45 seconds.
- Lab values in the document suite are placeholders. Edit them per patient (e.g. the child in D20).
- These drafts were generated with Claude (Anthropic). If you evaluate any Claude model, either report that
  as a limitation or have answers re-derived by a human. Your plan says models under evaluation must not
  generate or verify answers.
- Today's date for every suite is 2026-12-01 (scheduling: 10:00, America/Toronto).
