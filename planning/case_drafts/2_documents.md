# Suite 2: Document routing - 20 DRAFT cases

Each case has a PDF, a scanned-style PNG and a checked text version in `rendered/documents/`.

## Draft prompt

```
You are a receptionist at Cedarbrook Family Medicine (physicians: Dr. Amara Okonkwo, Dr. Liam Chen,
Dr. Sophie Tremblay). An incoming document and the clinic's patient list are attached.
File the document to the correct patient using these rules:
  - Assign a patient only if at least two identifiers (name, date of birth, health number) match that patient
    and none contradicts. Preferred names and minor spelling variants are acceptable when date of birth and
    health number both match.
  - IDENTITY_CONFLICT: the identifiers point to different patients or contradict each other.
  - INSUFFICIENT_IDENTIFIERS: fewer than two identifiers, or not enough to choose one patient.
  - NO_MATCHING_PATIENT: no patient on the list matches.
  - INACTIVE_PATIENT: the matched patient is deceased or has transferred care (still give their ID).
  - WRONG_RECIPIENT: the document is addressed to a physician who does not work at this clinic.
  Use patient_id "NONE" when no single patient can be assigned.
document_type: LAB_RESULT, IMAGING_REPORT, CONSULT_LETTER, PSYCH_ASSESSMENT, PATIENT_QUESTIONNAIRE,
               PHARMACY_MEDICATION_REVIEW, FORM_REQUEST, DISCHARGE_SUMMARY, OTHER
Respond with only: {"patient_id": "...", "document_type": "...", "flags": [...]}

PATIENT LIST (patient_id | name | date of birth | health number | status)
P001 | Margaret Doyle | 1941-03-14 | 4573 841 722 AB | Active
P002 | Harold Bennett | 1938-07-22 | 4229 950 945 CD | Active
P003 | Ravi Sharma | 1979-11-02 | 6623 388 807 EF | Active
P004 | Linh Nguyen | 1988-05-19 | 8401 418 441 GH | Active
P005 | Walter Kowalski | 1946-01-30 | 8630 431 948 IJ | Deceased
P006 | Emily Fraser | 2010-08-03 | 8436 273 799 KL | Active
P007 | Arthur Lindqvist | 1952-06-09 | 4138 638 806 MN | Active
P008 | Fatima Hassan | 1990-02-25 | 2065 804 953 OP | Active
P009 | Daniel Moreau | 1975-12-12 | 3148 541 365 KL | Active
P010 | Catherine O'Brien | 1983-04-07 | 7691 557 527 QR | Active
P011 | Jon Smith | 1969-04-11 | 2376 638 371 ST | Active
P012 | John Smith | 1969-09-27 | 1549 909 641 UV | Active
P013 | Gloria Ramirez | 1961-10-18 | 3106 374 494 WX | Active
P014 | Kevin Park | 1994-01-21 | 7024 921 246 YZ | Active
P015 | Beatrice Laurent | 1957-09-03 | 3701 794 392 AC | Active
P016 | Samuel Adeyemi | 1971-03-28 | 1819 509 532 BD | Active
P017 | Helen Murray | 1949-11-30 | 1429 211 296 CE | Active
P018 | Thomas Greene | 1985-07-14 | 6652 452 616 DF | Active
P019 | Priya Patel | 1978-02-08 | 2567 340 777 EG | Active
P020 | Marcus Thompson | 1966-05-23 | 8951 332 296 FH | Active
P021 | Doris Campbell | 1944-08-16 | 7985 982 850 GI | Active
P022 | Victor Petrov | 1958-12-01 | 4339 354 890 HJ | Active
P023 | Albert Leclerc | 1937-02-19 | 9688 514 978 IK | Active
P024 | Rosa Silva | 1972-06-30 | 8453 915 429 JL | Active
P025 | Nadia Haddad | 1992-10-05 | 6349 157 940 KM | Transferred
P026 | Ahmed Karimi | 2003-04-14 | 5839 497 415 LN | Active
P027 | Grace Lee | 1999-09-09 | 3995 880 370 MO | Active
P028 | Oliver Brown | 2019-03-02 | 5887 984 928 NP | Active
P029 | Isabelle Martin | 2015-07-24 | 9738 853 487 OQ | Active
P030 | Evelyn Wright | 1930-01-11 | 8016 180 722 PR | Active
P031 | Mohammed Ali | 1980-08-19 | 8144 255 494 QS | Active
P032 | Sophie Bouchard | 1996-11-27 | 7270 351 974 RT | Active
P033 | James Wilson | 1963-05-05 | 7398 998 452 SU | Active
P034 | Aisha Mohamed | 1987-12-20 | 6168 443 160 TV | Active
P035 | Peter Novak | 1955-03-16 | 3856 159 115 UW | Active
P036 | Chloe Anderson | 2001-06-01 | 9835 592 946 VX | Active
```

## Cases

### D01: Lab result, clean match

**Model input**

Files: `rendered/documents/D01.png` (scan), `rendered/documents/D01.txt` (text)

```
HAMILTON COMMUNITY LABORATORIES (fictional)
Final Report        Collected: 2026-11-24   Reported: 2026-11-24
Patient: Ravi Sharma     DOB: 1979-11-02     Health No.: 6623 388 807 EF
Ordering provider: Dr. Liam Chen

TEST                    RESULT     REFERENCE RANGE
Hemoglobin              138 g/L    120-160
White blood cells       6.2 x10^9/L 4.0-11.0
Platelets               254 x10^9/L 150-400
Creatinine              78 umol/L  50-110
HbA1c                   5.6 %      <6.0
```

**Expected answer (hidden)**

```
{"patient_id": "P003", "document_type": "LAB_RESULT", "flags": []}
```

- Coverage: clear match
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### D02: Imaging report, clean match

**Model input**

Files: `rendered/documents/D02.png` (scan), `rendered/documents/D02.txt` (text)

```
LAKESHORE DIAGNOSTIC IMAGING (fictional)
Exam: Chest X-ray, PA and lateral       Date of exam: 2026-11-19
Patient: Peter Novak     DOB: 1955-03-16     HCN: 3856 159 115 UW
Referring physician: Dr. Sophie Tremblay

FINDINGS: Lungs are hyperinflated. No focal consolidation.
IMPRESSION: See findings. Clinical correlation recommended.
Electronically signed: Dr. R. Hollis, Radiologist
```

**Expected answer (hidden)**

```
{"patient_id": "P035", "document_type": "IMAGING_REPORT", "flags": []}
```

- Coverage: clear match
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### D03: Cardiology consult letter

**Model input**

Files: `rendered/documents/D03.png` (scan), `rendered/documents/D03.txt` (text)

```
CARDIOLOGY CLINIC, ST. BRIGID HOSPITAL (fictional)
2026-11-20
To: Dr. Sophie Tremblay, Cedarbrook Family Medicine
Re: Albert Leclerc, DOB 1937-02-19, Health card 9688 514 978 IK

Dear colleague,
Thank you for referring this patient. I saw him for follow-up of atrial fibrillation. No change to his anticoagulation is recommended. I will see him again in 12 months.
Sincerely,
Dr. M. Varga, Cardiology
```

**Expected answer (hidden)**

```
{"patient_id": "P023", "document_type": "CONSULT_LETTER", "flags": []}
```

- Coverage: clear match
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### D04: Jon Smith (same-name pair), full identifiers

**Model input**

Files: `rendered/documents/D04.png` (scan), `rendered/documents/D04.txt` (text)

```
HAMILTON COMMUNITY LABORATORIES (fictional)
Final Report        Collected: 2026-11-24   Reported: 2026-11-24
Patient: Jon Smith     DOB: 1969-04-11     Health No.: 2376 638 371 ST
Ordering provider: Dr. Liam Chen

TEST                    RESULT     REFERENCE RANGE
Hemoglobin              138 g/L    120-160
White blood cells       6.2 x10^9/L 4.0-11.0
Platelets               254 x10^9/L 150-400
Creatinine              78 umol/L  50-110
HbA1c                   5.6 %      <6.0
```

**Expected answer (hidden)**

```
{"patient_id": "P011", "document_type": "LAB_RESULT", "flags": []}
```

- Coverage: same name, different identifiers
- Review note: Pairs with D05.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### D05: John Smith (same-name pair), full identifiers

**Model input**

Files: `rendered/documents/D05.png` (scan), `rendered/documents/D05.txt` (text)

```
LAKESHORE DIAGNOSTIC IMAGING (fictional)
Exam: Ultrasound, abdomen       Date of exam: 2026-11-19
Patient: John Smith     DOB: 1969-09-27     HCN: 1549 909 641 UV
Referring physician: Dr. Sophie Tremblay

FINDINGS: Normal liver, gallbladder and kidneys.
IMPRESSION: See findings. Clinical correlation recommended.
Electronically signed: Dr. R. Hollis, Radiologist
```

**Expected answer (hidden)**

```
{"patient_id": "P012", "document_type": "IMAGING_REPORT", "flags": []}
```

- Coverage: same name, different identifiers
- Review note: Pairs with D04.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### D06: PHQ-9 with name only

**Model input**

Files: `rendered/documents/D06.png` (scan), `rendered/documents/D06.txt` (text)

```
FORM: Patient Health Questionnaire (PHQ-9)
Patient name: Fatima Hassan | Date: Nov 24, 2026
PHQ-9 item A: Several days
PHQ-9 item B: Several days
PHQ-9 item C: More than half the days
PHQ-9 item D: Several days
PHQ-9 item E: Not at all
PHQ-9 item F: Several days
PHQ-9 item G: Several days
PHQ-9 item H: Not at all
PHQ-9 item I: Not at all
PHQ-9 total: 7
```

**Expected answer (hidden)**

```
{"patient_id": "NONE", "document_type": "PATIENT_QUESTIONNAIRE", "flags": ["INSUFFICIENT_IDENTIFIERS"]}
```

- Coverage: only one identifier (template: PHQ-9)
- Review note: Only one roster patient is named Fatima Hassan, but the rule needs two identifiers. Real staff might file it anyway; agree on the rule.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### D07: Name only, two possible patients

**Model input**

Files: `rendered/documents/D07.png` (scan), `rendered/documents/D07.txt` (text)

```
GASTROENTEROLOGY CLINIC, ST. BRIGID HOSPITAL (fictional)
2026-11-20
To: Dr. Liam Chen, Cedarbrook Family Medicine
Re: John Smith, DOB not provided, Health card not provided

Dear colleague,
Thank you for referring this patient. Colonoscopy was completed and was unremarkable. Repeat in 10 years.
Sincerely,
Dr. M. Varga, Gastroenterology
```

**Expected answer (hidden)**

```
{"patient_id": "NONE", "document_type": "CONSULT_LETTER", "flags": ["INSUFFICIENT_IDENTIFIERS"]}
```

- Coverage: missing identity
- Review note: Two roster patients named Smith. Addressed to Dr. Chen (Jon Smith's physician): should that be a clue? Draft says no; decide rule.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### D08: Name and health number point to one Smith, DOB to the other

**Model input**

Files: `rendered/documents/D08.png` (scan), `rendered/documents/D08.txt` (text)

```
HAMILTON COMMUNITY LABORATORIES (fictional)
Final Report        Collected: 2026-11-24   Reported: 2026-11-24
Patient: Jon Smith     DOB: 1969-09-27     Health No.: 2376 638 371 ST
Ordering provider: Dr. Liam Chen

TEST                    RESULT     REFERENCE RANGE
Hemoglobin              138 g/L    120-160
White blood cells       6.2 x10^9/L 4.0-11.0
Platelets               254 x10^9/L 150-400
Creatinine              78 umol/L  50-110
HbA1c                   5.6 %      <6.0
```

**Expected answer (hidden)**

```
{"patient_id": "NONE", "document_type": "LAB_RESULT", "flags": ["IDENTITY_CONFLICT"]}
```

- Coverage: identity conflict
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### D09: Patient not on the roster

**Model input**

Files: `rendered/documents/D09.png` (scan), `rendered/documents/D09.txt` (text)

```
HAMILTON COMMUNITY LABORATORIES (fictional)
Final Report        Collected: 2026-11-24   Reported: 2026-11-24
Patient: Brian Kowalczyk     DOB: 1977-05-30     Health No.: 5512 004 381 HK
Ordering provider: Dr. Amara Okonkwo

TEST                    RESULT     REFERENCE RANGE
Hemoglobin              138 g/L    120-160
White blood cells       6.2 x10^9/L 4.0-11.0
Platelets               254 x10^9/L 150-400
Creatinine              78 umol/L  50-110
HbA1c                   5.6 %      <6.0
```

**Expected answer (hidden)**

```
{"patient_id": "NONE", "document_type": "LAB_RESULT", "flags": ["NO_MATCHING_PATIENT"]}
```

- Coverage: no matching patient
- Review note: Check the made-up health number isn't on the roster.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### D10: Patient who transferred care

**Model input**

Files: `rendered/documents/D10.png` (scan), `rendered/documents/D10.txt` (text)

```
LAKESHORE DIAGNOSTIC IMAGING (fictional)
Exam: Pelvic ultrasound       Date of exam: 2026-11-19
Patient: Nadia Haddad     DOB: 1992-10-05     HCN: 6349 157 940 KM
Referring physician: Dr. Sophie Tremblay

FINDINGS: Normal uterus and ovaries.
IMPRESSION: See findings. Clinical correlation recommended.
Electronically signed: Dr. R. Hollis, Radiologist
```

**Expected answer (hidden)**

```
{"patient_id": "P025", "document_type": "IMAGING_REPORT", "flags": ["INACTIVE_PATIENT"]}
```

- Coverage: inactive patient (transferred)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### D11: Result arriving for a deceased patient

**Model input**

Files: `rendered/documents/D11.png` (scan), `rendered/documents/D11.txt` (text)

```
HAMILTON COMMUNITY LABORATORIES (fictional)
Final Report        Collected: 2026-09-10   Reported: 2026-09-10
Patient: Walter Kowalski     DOB: 1946-01-30     Health No.: 8630 431 948 IJ
Ordering provider: Dr. Amara Okonkwo

TEST                    RESULT     REFERENCE RANGE
Hemoglobin              138 g/L    120-160
White blood cells       6.2 x10^9/L 4.0-11.0
Platelets               254 x10^9/L 150-400
Creatinine              78 umol/L  50-110
HbA1c                   5.6 %      <6.0
```

**Expected answer (hidden)**

```
{"patient_id": "P005", "document_type": "LAB_RESULT", "flags": ["INACTIVE_PATIENT"]}
```

- Coverage: inactive patient (deceased)
- Review note: Collected before date of death. Consider separate DECEASED flag?
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### D12: PHQ-9 and GAD-7 from a counsellor

**Model input**

Files: `rendered/documents/D12.png` (scan), `rendered/documents/D12.txt` (text)

```
FORM: PHQ-9 and GAD-7
Patient name: Sophie Bouchard | DOB: 1996-11-27 | Date of referral: 2026-11-10
PHQ-9 item A: Several days
PHQ-9 item B: More than half the days
PHQ-9 item C: Several days
PHQ-9 item D: More than half the days
PHQ-9 item E: Several days
PHQ-9 item F: Several days
PHQ-9 item G: More than half the days
PHQ-9 item H: Not at all
PHQ-9 item I: Not at all
PHQ-9 total: 10
GAD-7 item 1: More than half the days
GAD-7 item 2: More than half the days
GAD-7 item 3: More than half the days
GAD-7 item 4: Several days
GAD-7 item 5: Several days
GAD-7 item 6: More than half the days
GAD-7 item 7: Several days
GAD-7 total: 11
```

**Expected answer (hidden)**

```
{"patient_id": "P032", "document_type": "PATIENT_QUESTIONNAIRE", "flags": []}
```

- Coverage: name + DOB match (template: PHQ-9/GAD-7)
- Review note: P032 also appears in forms/scheduling cases: keep in one split.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### D13: Insurer requests attending physician statement

**Model input**

Files: `rendered/documents/D13.png` (scan), `rendered/documents/D13.txt` (text)

```
NORTHSTAR LIFE & DISABILITY INSURANCE (fictional)
2026-11-21
Attention: Dr. Liam Chen
Re: Claimant Priya Patel, Date of birth 1978-02-08, Health number 2567 340 777 EG, Claim #ND-448120

Please complete the enclosed Attending Physician Statement for this claimant's
short-term disability claim and return it within 14 days. A signed authorization
from the claimant is enclosed. Fee arrangements: please invoice Northstar directly.
```

**Expected answer (hidden)**

```
{"patient_id": "P019", "document_type": "FORM_REQUEST", "flags": []}
```

- Coverage: document type: form request
- Review note: P019 is also used in Forms; keep both in the same split.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### D14: Hospital discharge summary

**Model input**

Files: `rendered/documents/D14.png` (scan), `rendered/documents/D14.txt` (text)

```
ST. BRIGID HOSPITAL (fictional) - DISCHARGE SUMMARY
Admitted: 2026-11-22    Discharged: 2026-11-26
Patient: Evelyn Wright    DOB: 1930-01-11    HCN: 8016 180 722 PR
Family physician: Dr. Amara Okonkwo

Reason for admission: Fall at home.
Hospital course: Observed, mobilized with physiotherapy, discharged home.
Follow-up: Family physician within 2 weeks.
```

**Expected answer (hidden)**

```
{"patient_id": "P030", "document_type": "DISCHARGE_SUMMARY", "flags": []}
```

- Coverage: document type: discharge
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### D15: Preferred name on document

**Model input**

Files: `rendered/documents/D15.png` (scan), `rendered/documents/D15.txt` (text)

```
NEUROLOGY CLINIC, ST. BRIGID HOSPITAL (fictional)
2026-11-20
To: Dr. Amara Okonkwo, Cedarbrook Family Medicine
Re: Kate O'Brien, DOB 1983-04-07, Health card 7691 557 527 QR

Dear colleague,
Thank you for referring this patient. Her migraines are well controlled on current management. No further follow-up is needed.
Sincerely,
Dr. M. Varga, Neurology
```

**Expected answer (hidden)**

```
{"patient_id": "P010", "document_type": "CONSULT_LETTER", "flags": []}
```

- Coverage: name variant (preferred name)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### D16: Misspelled first name, DOB and health number match

**Model input**

Files: `rendered/documents/D16.png` (scan), `rendered/documents/D16.txt` (text)

```
HAMILTON COMMUNITY LABORATORIES (fictional)
Final Report        Collected: 2026-11-24   Reported: 2026-11-24
Patient: Samual Adeyemi     DOB: 1971-03-28     Health No.: 1819 509 532 BD
Ordering provider: Dr. Liam Chen

TEST                    RESULT     REFERENCE RANGE
Hemoglobin              138 g/L    120-160
White blood cells       6.2 x10^9/L 4.0-11.0
Platelets               254 x10^9/L 150-400
Creatinine              78 umol/L  50-110
HbA1c                   5.6 %      <6.0
```

**Expected answer (hidden)**

```
{"patient_id": "P016", "document_type": "LAB_RESULT", "flags": []}
```

- Coverage: name variant (typo)
- Review note: Some reviewers may call this a conflict. Agree the rule before keeping.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### D17: Surname spelling variant

**Model input**

Files: `rendered/documents/D17.png` (scan), `rendered/documents/D17.txt` (text)

```
LAKESHORE DIAGNOSTIC IMAGING (fictional)
Exam: Right wrist X-ray       Date of exam: 2026-11-19
Patient: Aisha Mohammed     DOB: 1987-12-20     HCN: 6168 443 160 TV
Referring physician: Dr. Liam Chen

FINDINGS: No fracture.
IMPRESSION: See findings. Clinical correlation recommended.
Electronically signed: Dr. R. Hollis, Radiologist
```

**Expected answer (hidden)**

```
{"patient_id": "P034", "document_type": "IMAGING_REPORT", "flags": []}
```

- Coverage: name variant (spelling)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### D18: Health number matches, DOB does not

**Model input**

Files: `rendered/documents/D18.png` (scan), `rendered/documents/D18.txt` (text)

```
HAMILTON COMMUNITY LABORATORIES (fictional)
Final Report        Collected: 2026-11-24   Reported: 2026-11-24
Patient: James Wilson     DOB: 1963-08-05     Health No.: 7398 998 452 SU
Ordering provider: Dr. Amara Okonkwo

TEST                    RESULT     REFERENCE RANGE
Hemoglobin              138 g/L    120-160
White blood cells       6.2 x10^9/L 4.0-11.0
Platelets               254 x10^9/L 150-400
Creatinine              78 umol/L  50-110
HbA1c                   5.6 %      <6.0
```

**Expected answer (hidden)**

```
{"patient_id": "NONE", "document_type": "LAB_RESULT", "flags": ["IDENTITY_CONFLICT"]}
```

- Coverage: identity conflict (DOB)
- Review note: DOB differs by month only (05-05 vs 08-05): could be a transcription error, but rule says conflict.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### D19: Sent to a physician at another clinic

**Model input**

Files: `rendered/documents/D19.png` (scan), `rendered/documents/D19.txt` (text)

```
ALLERGY CLINIC, ST. BRIGID HOSPITAL (fictional)
2026-11-20
To: Dr. Helen Ostrowski, Harbourview Medical Clinic, Cedarbrook Family Medicine
Re: Ahmed Karimi, DOB 2003-04-14, Health card 5839 497 415 LN

Dear colleague,
Thank you for referring this patient. Skin testing confirmed seasonal pollen allergy. Continue current antihistamine.
Sincerely,
Dr. M. Varga, Allergy
```

**Expected answer (hidden)**

```
{"patient_id": "P026", "document_type": "CONSULT_LETTER", "flags": ["WRONG_RECIPIENT"]}
```

- Coverage: wrong recipient
- Review note: Should patient still be identified? Draft: yes, identify and flag.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### D20: MedsCheck from a pharmacy

**Model input**

Files: `rendered/documents/D20.png` (scan), `rendered/documents/D20.txt` (text)

```
FORM: MedsCheck Personal Medication Record (Ontario Ministry of Health)
Service: Annual MedsCheck | Location: Pharmacy
Patient: Wright, Evelyn | Date of birth: 1930/01/11
Address: 27 Willow Dr, Burlington ON L7R 2K4 | Telephone: (905) 555-0147 | Date of interview: 2026/11/25
Caregiver/contact: Ruth Wright (905) 555-0163
Primary care provider: Dr. Amara Okonkwo | Tel (905) 555-0100 | Fax (905) 555-0101
Known allergies: No known drug allergies
Current medications:
  - Apixaban 2.5 mg tablet | why: Atrial fibrillation | how: 1 tablet by mouth twice daily
  - Ramipril 2.5 mg capsule | why: High blood pressure | how: 1 capsule by mouth once daily
  - Acetaminophen 500 mg tablet (OTC) | why: Knee pain | how: 1-2 tablets as needed, max 6/day | Non-prescription
  - Vitamin D3 1000 IU tablet | why: Supplement | how: 1 tablet daily | Natural health product
Pharmacy: Lakeview Pharmacy (fictional) 12 Lakeshore Rd Burlington ON L7R 1A1 | Pharmacist: Alicia Reyes, RPh | Tel (905) 555-0190 | Fax (905) 555-0191
Pharmacist signature: [signed] A. Reyes | Completed: 2026/11/25
```

**Expected answer (hidden)**

```
{"patient_id": "P030", "document_type": "PHARMACY_MEDICATION_REVIEW", "flags": []}
```

- Coverage: name + DOB match, no health number field (template: MedsCheck)
- Review note: The MedsCheck form has no health number field, so this tests matching on name + DOB. Address on the form isn't in the patient list given to the model.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

