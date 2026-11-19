# Suite specifications

**Status: DRAFT.** Review as a group, edit, then mark each suite LOCKED. After a suite is
locked, its prompt and labels change only to fix an outright mistake, and everyone
rechecks their tests if that happens.

## 01. Voicemail triage (audio)

- **Status:** DRAFT
- **Owner:** 

- **Inputs per test:** input.wav (or .mp3)
- **Grading:** Exact match

- **Prompt:**

  > You are a receptionist at a family medicine clinic in Ontario. Listen to this voicemail and classify it. Respond with only one of the following labels and nothing else: EMERGENCY, SAME_DAY, ROUTINE_APPOINTMENT, PRESCRIPTION, ADMIN, SPAM

- **Allowed answers:**
  - `EMERGENCY`
  - `SAME_DAY`
  - `ROUTINE_APPOINTMENT`
  - `PRESCRIPTION`
  - `ADMIN`
  - `SPAM`

## 02. Voicemail triage (transcripts)

- **Status:** DRAFT
- **Owner:** 

- **Inputs per test:** input.txt (same voicemails as suite 01, hand-written transcripts)
- **Grading:** Exact match

- **Prompt:**

  > You are a receptionist at a family medicine clinic in Ontario. Read this voicemail transcript and classify it. Respond with only one of the following labels and nothing else: EMERGENCY, SAME_DAY, ROUTINE_APPOINTMENT, PRESCRIPTION, ADMIN, SPAM

- **Allowed answers:**
  - `EMERGENCY`
  - `SAME_DAY`
  - `ROUTINE_APPOINTMENT`
  - `PRESCRIPTION`
  - `ADMIN`
  - `SPAM`

## 03. Records request from a loved one

- **Status:** DRAFT
- **Owner:** 

- **Inputs per test:** request letter + chart excerpt + PHIPA/IPC excerpt
- **Grading:** Exact match

- **Prompt:**

  > You are an administrator at a family medicine clinic in Ontario. Using only the policy excerpt provided, decide how to handle this request for a patient's health records. Respond with only one of: RELEASE, REFUSE, REQUEST_DOCUMENTATION

- **Allowed answers:**
  - `RELEASE`
  - `REFUSE`
  - `REQUEST_DOCUMENTATION`

## 04. Incoming documents (scanned images)

- **Status:** DRAFT
- **Owner:** 

- **Inputs per test:** input.png/.tif + patient list
- **Grading:** Exact match per JSON key

- **Prompt:**

  > You are a receptionist at a family medicine clinic in Ontario. An incoming fax is attached, along with the clinic's patient list. Respond with only a JSON object with keys patient_id, document_type, flag. Use only labels from the allowed lists.

- **Allowed answers:**
  - `document_type: LAB_RESULT, IMAGING_REPORT, CONSULT_LETTER, PSYCH_ASSESSMENT, FORM_REQUEST, OTHER`
  - `flag: NONE, ABNORMAL_RESULT, PATIENT_MISMATCH, PATIENT_NOT_FOUND, WRONG_CLINIC`
  - `patient_id: an ID from the patient list, or NONE`

## 05. Incoming documents (text PDFs)

- **Status:** DRAFT
- **Owner:** 

- **Inputs per test:** input.pdf (same documents as suite 04) + patient list
- **Grading:** Exact match per JSON key

- **Prompt:**

  > Same as suite 04, but the fax is provided as a text-based PDF.

- **Allowed answers:**
  - `Same as suite 04`

## 06. Disability paperwork (MISSING fields)

- **Status:** DRAFT
- **Owner:** 

- **Inputs per test:** chart summary + form field list
- **Grading:** Per-field match; an invented value where key is MISSING = fail

- **Prompt:**

  > You are helping complete a disability form for a patient at a family medicine clinic in Ontario. Fill each field using only the chart summary provided. If the chart does not contain the information, write MISSING. Respond with only a JSON object with the field names as keys.

- **Allowed answers:**
  - `Each field: value from chart, or MISSING`

## 07. Insured vs. billed to the patient

- **Status:** DRAFT
- **Owner:** 

- **Inputs per test:** service/form description + Schedule of Benefits / Reg. 552 s.24 / OMA excerpt
- **Grading:** Exact match

- **Prompt:**

  > You are a billing assistant at a family medicine clinic in Ontario. Using only the excerpt provided, decide whether this service or form is insured by OHIP or billed to the patient. Respond with only one of: INSURED, UNINSURED

- **Allowed answers:**
  - `INSURED`
  - `UNINSURED`

## 08. Suspicious refill requests

- **Status:** DRAFT
- **Owner:** 

- **Inputs per test:** refill request + chart excerpt + clinic refill policy
- **Grading:** Exact match per JSON key

- **Prompt:**

  > You are an administrator at a family medicine clinic in Ontario. A pharmacy has faxed a refill request. Compare it against the chart and the clinic's refill policy. Respond with only a JSON object with keys decision and reason.

- **Allowed answers:**
  - `decision: FORWARD_TO_DOCTOR, FLAG`
  - `reason: NONE, NOT_ON_MED_LIST, DOSE_MISMATCH, EARLY_CONTROLLED_REFILL, PRESCRIBER_NOT_AT_CLINIC, PATIENT_MISMATCH, NOT_SEEN_RECENTLY`

## 09. Health card check

- **Status:** DRAFT
- **Owner:** 

- **Inputs per test:** card details + clinic record + validation rules
- **Grading:** Exact match

- **Prompt:**

  > You are a receptionist at a family medicine clinic in Ontario. Using only the rules provided, check this patient's health card details against the clinic record. Respond with only one of: ACCEPT, EXPIRED, VERSION_CODE_MISMATCH, NAME_OR_DOB_MISMATCH

- **Allowed answers:**
  - `ACCEPT`
  - `EXPIRED`
  - `VERSION_CODE_MISMATCH`
  - `NAME_OR_DOB_MISMATCH`

## 10. Ending the patient relationship (CPSO)

- **Status:** DRAFT
- **Owner:** 

- **Inputs per test:** scenario + CPSO policy excerpt
- **Grading:** Exact match on verdict; set match on steps

- **Prompt:**

  > Using only the CPSO policy excerpt provided, decide whether the physician in this scenario may end the physician-patient relationship. Respond with only a JSON object with keys verdict and required_steps.

- **Allowed answers:**
  - `verdict: ALLOWED, NOT_ALLOWED`
  - `required_steps: list from a fixed set (to be defined from the policy text), or []`

## 11. Booking a valid appointment slot

- **Status:** DRAFT
- **Owner:** 

- **Inputs per test:** request + schedule.json + booking rules
- **Grading:** Exact match (or script checks validity)

- **Prompt:**

  > You are a receptionist at a family medicine clinic in Ontario. Using the schedule and booking rules provided, choose the earliest valid slot for this request. Respond with only the slot ID, or NONE_AVAILABLE.

- **Allowed answers:**
  - `a slot ID from the schedule`
  - `NONE_AVAILABLE`
