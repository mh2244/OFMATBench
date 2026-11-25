# Cases: how the benchmark was built

This folder is the source of every case. The benchmark itself is generated from it into `../suites/`
by `tools/release.py`. `case_manifest.csv` records each case's status, author, reviewer and review comments.

## Files

| Path | Contents |
|---|---|
| `case_data/*.json` | **The source of truth.** Every case's inputs and answer key |
| `case_data/prompts/*.txt` | Prompt template for each suite |
| `case_data/schedule.json`, `requests.json` | Scheduling: clinic schedule, and patient requests with hidden constraints |
| `Voicemail/` | Voicemail recordings. Each script in `voicemail.json` was read verbatim, so the script is the transcript |
| `rendered/` | Generated inputs (PDF, PNG, text version), requisition answer keys drawn on the form, and `handwritten/` photos |
| `1_voicemail.md` ... `5_scheduling.md` | Review files: prompt, model input, answer key, coverage and notes for each case |
| `case_manifest.csv` | One row per case: patients, dev/test split, inputs, answer, status (`FINAL`/`DROPPED`), author, reviewer, comments |
| `tools/fill_templates.py` | Fills the real templates with case data; renders PDFs to PNG |
| `tools/build_cases.py` | Rebuilds `rendered/`, the review files and the generated manifest columns |
| `tools/check_schedule.py` | Computes scheduling answers from the hidden constraints |
| `tools/release.py` | Writes `../suites/` from the `FINAL` cases |

## Where each template is used

| Template | Suite | How |
|---|---|---|
| `IPC_PHIPA_request_form.pdf` | Authorization | Access requests (patient, substitute decision-maker, estate trustee, parent) |
| `ON_HealthAtHome_PHIPA_request_form.pdf` | Authorization | Consents to release to a third party (relative, insurer, lawyer, residence) |
| `requisition_form.pdf` | Forms | Ontario Laboratory Requisition; answer keys are drawn on the real form for review |
| `PHQ9-and-GAD7-1.pdf`, `PHQ_9.pdf` | Documents | Completed questionnaires (D06, D12) |
| `MedsCheck_form.png` | Documents | Completed pharmacy MedsCheck record (D20) |

All forms in the authorization suite except A19's were filled in by hand and photographed; A13 reuses A12's
form. D06, D12 and D20 are also handwritten. Other inputs are generated text documents, phone messages and chart extracts.

## Editing a case

1. Edit `case_data/*.json` (never the files in `rendered/`).
2. From this folder: `python tools/build_cases.py --templates ../data/templates`.
   The script keeps the hand-filled manifest columns (`suggested_split`, `status`, `author`, `reviewer`, `comments`).
3. Have someone other than the author review the change and update the manifest.
4. From the repository root: `python cases/tools/release.py`.

## Notes

- The records policy is fictional and simplifies PHIPA.
- Every typed form carries a small "FICTIONAL TEST DATA - OFMATBench" stamp.
- The Ontario Health atHome form carries that organization's logo. Don't publish filled copies.
- Grading of the forms suite uses agreed normalization rules (e.g. "Other: TSH" = "TSH"; test order ignored).
