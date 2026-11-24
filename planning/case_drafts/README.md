# Case drafts (100 = 5 suites x 20), built on the real templates

**Status: DRAFT.** Nothing here is ground truth until someone other than its author has checked it.
This is the second version of the drafts. The first version (plain-text documents, disability form) was removed
and is still in the Git history. Voicemail and scheduling are unchanged from it; documents, records access and
forms now use the templates in `data/templates/`.

## Where each template is used

| Template | Suite | How |
|---|---|---|
| `IPC_PHIPA_request_form.pdf` | 3 Records access | Filled access requests (patient, SDM, estate trustee, parent; one unsigned, two conflicting) |
| `ON_HealthAtHome_PHIPA_request_form.pdf` | 3 Records access | Filled consents (sister, insurer, lawyer, partner; unsigned, withdrawn, past end date, out of scope) |
| `requisition_form.pdf` | 4 Forms | **Forms suite is now the Ontario Lab Requisition.** Answer keys are drawn on the real form for review |
| `PHQ9-and-GAD7-1.pdf`, `PHQ_9.pdf` | 2 Documents | Completed questionnaires arriving at the clinic (D06, D12) |
| `MedsCheck_form.png` | 2 Documents | D20: a completed pharmacy MedsCheck record (values overlaid on the screenshot). The build looks for `MedsCheck*.png` in `data/templates/` |
| `SPARK_tool_patient_version.pdf` | none | Not used |

Seven records-access cases and 17 document cases keep generic inputs (phone messages, letters, lab reports),
as before.

## Files

| Path | Contents |
|---|---|
| `1_voicemail.md` ... `5_scheduling.md` | Review files: prompt, model input, expected answer, coverage, review notes |
| `case_data/*.json` | **The source of truth.** Edit cases here |
| `case_data/prompts/*.txt` | Shared prompt per suite |
| `case_data/schedule.json`, `requests.json` | Scheduling schedule and requests (with hidden constraints) |
| `tools/fill_templates.py` | Fills the real templates; renders PDFs to PNG |
| `tools/build_cases.py` | Rebuilds everything in `rendered/`, the review files and the manifest |
| `tools/check_schedule.py` | Scheduling answer key / checker |
| `rendered/` | Generated inputs (PDF, PNG scan, text version) and requisition answer keys. Don't edit by hand |
| `case_manifest.csv` | One row per case: patients used, suggested split, input files, expected answer |
| `old_4_forms_disability.md` | v1 disability-form cases, kept for reference |

## Rebuilding after you edit a case

From this folder (`planning/case_drafts/`):

```bash
pip install pypdf reportlab pypdfium2 pdfplumber
python tools/build_cases.py --templates ../../data/templates
```

## Before using any case

Same rules as the first version:
- Pick 10 per suite (2 dev + 8 test). Use the `patients` column to keep dev and test patients apart.
- Review every answer against its source and fill in `author` / `reviewer`.
- Voicemail priority needs a clinician-reviewed protocol; the records policy simplifies PHIPA and must be checked.
- These drafts were generated with Claude. Don't evaluate a Claude model without reporting this,
  or re-derive answers by hand.

New in this version:
- Every filled form carries a small "FICTIONAL TEST DATA - OFMATBench" stamp at the bottom.
- The forms suite now needs agreed normalization rules (e.g. "Other: TSH" = "TSH"; test-list order ignored).
- The Ontario Health atHome form carries that organization's logo. Fine for testing; mention it, and
  don't publish filled copies.
