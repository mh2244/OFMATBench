# Hard split (v1.1) tracker

**Status (Nov 30):** done. All 50 hard cases are FINAL in `cases/case_manifest.csv` and were run on Nov 26
(`results/summary_hard/`). This file is kept as a record.

**Why:** in the v1.0 results, documents (94–100%) and scheduling (90–100%) were near ceiling for every model, and
about half the authorization and forms cases were solved by every model in every run. The hard split adds 10 new
cases per suite, built **after** seeing the v1.0 results, and is run and reported **separately**.
v1.0 cases, prompts, inputs and results are unchanged.

**Convention (PR #18):** hard cases live in the same suites, are numbered **21–30**, and have
`suggested_split = hard` in `cases/case_manifest.csv`. Run them with `python harness/run.py --split hard`; results
go to `results/summary_hard/`.

**Rules for every hard case**
- Same prompts, rules and grading as v1.0.
- Harder through extra reasoning steps, messy inputs and handwriting, **never through unclear instructions**:
  every case needs one answer a careful reviewer agrees on.
- **Blind solve:** the reviewer answers the case *without looking at the key* and writes their answer in the
  manifest comments. If it differs from the key, fix the case (or drop it) before marking it FINAL.
- Build and review everything, mark FINAL, then release (`python cases/tools/release.py --hard-only`) and run all
  models once. No edits after models have seen the cases.
- Don't edit v1.0 cases (01–20); their inputs must stay exactly as the models saw them.

**Who does what**

| Cases | Author | Where | Built by |
|---|---|---|---|
| V21–V30 | Coco (PR #18) | `case_data/voicemail.json` | `build_cases.py` |
| D/A/R/S 21–25 | Maggie (reviewed by Coco) | `case_data/documents.json`, `authorization.json`, `requisition.json`, `requests.json` | `build_cases.py` |
| D/A/R/S 26–30 | Amelia (PR #19) | `case_data/documents.json`, `authorization.json`, `requisition.json`, `requests.json` | `build_cases.py` |

Status values match `cases/case_manifest.csv`: UNREVIEWED → FINAL (or DROPPED).

| Case | Author | Difficulty feature | Handwritten | Status |
|---|---|---|---|---|
| V21–V30 | Coco | accents, spelled pinyin names, sound-alike drugs, phone-line audio and background noise, cut-off numbers | — | FINAL |
| D21 | Maggie | Jon/John Smith near-duplicate; ink smudge hides part of the health number; faxed | no | FINAL |
| D22 | Maggie | health number with transposed digits → IDENTITY_CONFLICT; faxed | no | FINAL |
| D23 | Maggie | married name; transferred patient → INACTIVE_PATIENT; faxed | no | FINAL |
| D24 | Maggie | two-page fax; cover sheet to an outside physician → WRONG_RECIPIENT | cover sheet (D24-1_Hand) ✓ | FINAL |
| D25 | Maggie | last-name-first, DD/MM/YYYY date, dashed health number; faxed | D25_Hand ✓ (cursive 5 in the health number, confirmed by a groupmate) | FINAL |
| D26 | Amelia | another patient's health number hidden in a footer → IDENTITY_CONFLICT | no | FINAL |
| D27 | Amelia | deceased patient + wrong recipient (two flags) | no | FINAL |
| D28 | Amelia | psychoeducational assessment (PSYCH_ASSESSMENT), parents named | no | FINAL |
| D29 | Amelia | similarly named physician at another clinic → WRONG_RECIPIENT | no | FINAL |
| D30 | Amelia | immunization notice (OTHER), accented name, DOB in words | no | FINAL |
| A21 | Maggie | consent past its stated end date → REQUEST_DOCUMENTATION | consent form (A21_Hand) ✓ | FINAL |
| A22 | Maggie | consent withdrawn in a later chart note → REFUSE | consent form (A22_Hand) ✓ | FINAL |
| A23 | Maggie | POA for property only; SDM on file is someone else → REFUSE | request form (A23_Hand) ✓ | FINAL |
| A24 | Maggie | patient turned 16 ten days before the request (date arithmetic) → REFUSE | request form (A24_Hand) ✓ | FINAL |
| A25 | Maggie | will names one trustee, court certificate on file names another → ESCALATE | request form (A25_Hand) ✓ | FINAL |
| A26 | Amelia | insurer request partly inside the consent → RELEASE (in-scope part) | ✓ | FINAL |
| A27 | Amelia | POA for personal care, but patient reassessed as capable → REFUSE | ✓ | FINAL |
| A28 | Amelia | police without a warrant but with the patient's consent → RELEASE | ✓ | FINAL |
| A29 | Amelia | estate certificate said to be attached but missing → REQUEST_DOCUMENTATION | ✓ | FINAL |
| A30 | Amelia | lawyer's consent looks altered → ESCALATE | ✓ | FINAL |
| R21 | Maggie | two addenda (add, then cancel); phenytoin → vitamin D insured | no | FINAL |
| R22 | Maggie | replacement card: corrected version code (not CONFLICT); legal vs preferred name | no | FINAL |
| R23 | Maggie | PSA insured for monitoring after prostatectomy ("no symptoms" distractor) | no | FINAL |
| R24 | Maggie | workplace exposure with an open WSIB claim → payer WSIB | no | FINAL |
| R25 | Maggie | two health numbers with no correction → CONFLICT; osteopenia only in imaging history | no | FINAL |
| R26 | Amelia | health number corrected in a later note; "lytes" and ACR | no | FINAL |
| R27 | Amelia | two addenda (add vitamin D and ALT, then cancel ALT); PSA monitoring | no | FINAL |
| R28 | Amelia | chart uses married name; OHIP card has the legal name | no | FINAL |
| R29 | Amelia | version code conflicts, sex not recorded, insurer pays | no | FINAL |
| R30 | Amelia | PSA insured from symptoms and exam; vitamin D without criteria → UNINSURED | no | FINAL |
| S21 | Maggie | any physician; two days; excluded call window; tie-break | no | FINAL |
| S22 | Maggie | physical: first open pair crosses lunch and a reserved slot | no | FINAL |
| S23 | Maggie | urgent same-day request that cannot fit today → NO_SLOT | no | FINAL |
| S24 | Maggie | rescheduling with two acceptable windows | no | FINAL |
| S25 | Maggie | physical; self-corrected day; start and end limits | no | FINAL |
| S26 | Amelia | parent books for a child with a different physician | no | FINAL |
| S27 | Amelia | physical late morning: reserved slot and lunch both block the pair | no | FINAL |
| S28 | Amelia | form visit in a narrow window next to a reserved slot | no | FINAL |
| S29 | Amelia | urgent same-day, any physician: tie-break beats the own physician | no | FINAL |
| S30 | Amelia | self-corrected relative date with a start and end window | no | FINAL |

**Similar pairs (fine, but mention on the website as variants):** R21 / R27 (two addenda), S22 / S27 (physical blocked
by lunch and a reserved slot), R23 / R27 / R30 (PSA insured). R25 and R26 both use a fictional patient named
Elena Vasquez with different details; they are independent cases.

**Points for the blind solver to watch (Maggie's cases)**
- D22: the key treats a transposed health-number digit as a contradiction (IDENTITY_CONFLICT).
- A22: the key requires citing R1 (withdrawn consent). A model citing only R2 is marked wrong.
- R24: "urinalysis" maps to "Urinalysis (Chemical)", the only urinalysis on the form.
- Handwritten photos differ from the typed reference in a few fields that don't affect the answer (phone and fax
  digits, an unticked title box); each case's review note lists them.

## How to add or change a hard case

1. Add or edit the case in the normal case file (`cases/case_data/voicemail.json`, `documents.json`,
   `authorization.json`, `requisition.json` or `requests.json`) with an ID from 21 to 30.
   Multi-page or faxed documents use `"pages"` and `"fax"` (see D21–D25).
2. From `cases/`: `python tools/build_cases.py --templates ../data/templates`. New cases 21–30 get
   `suggested_split = hard` and status UNREVIEWED in `case_manifest.csv`; the review files (`1_voicemail.md` to
   `5_scheduling.md`) list every case.
3. Handwritten photos: `<ID>_Hand.JPG` (or `<ID>-<n>_Hand.JPG` for one page or form of several) in
   `cases/rendered/<documents|authorization>/handwritten/`.
4. A groupmate other than the author reviews (blind solve for 21–25), then sets status to FINAL.
5. Release: `python cases/tools/release.py --hard-only` (only FINAL hard cases; v1.0 files in `suites/` untouched).
   Then `python harness/run.py --split hard`.
