# Suite 4: Form completion (Ontario Laboratory Requisition) - 30 cases

The model gets the chart extract and the physician's order (and optionally `rendered/forms/blank_requisition.png`) and returns the field values as JSON.
Each answer key is also drawn onto the real requisition in `rendered/forms/answer_keys/` so reviewers can check it visually.

## Prompt

```
You are a medical office assistant at Cedarbrook Family Medicine in Ontario. Prepare an Ontario Laboratory
Requisition (form 4422-84) for the physician's order, using ONLY the chart extract and the order.

Fields:
  patient_last_name, patient_first_names   As on the patient's OHIP card (legal name, not a nickname)
  health_number                            10 digits, no spaces
  version_code                             2 letters
  date_of_birth                            YYYY-MM-DD
  sex                                      M or F
  payer                                    OHIP_INSURED, THIRD_PARTY_UNINSURED or WSIB
  tests                                    Tests ordered, using these names exactly as printed on the form:
  - Glucose (Random)
  - Glucose (Fasting)
  - HbA1C
  - Creatinine (eGFR)
  - Uric Acid
  - Sodium
  - Potassium
  - ALT
  - Alk. Phosphatase
  - Bilirubin
  - Albumin
  - Lipid Assessment
  - Albumin / Creatinine Ratio, Urine
  - Urinalysis (Chemical)
  - CBC
  - Prothrombin Time (INR)
  - Pregnancy Test (Urine)
  - Mononucleosis Screen
  - Rubella
  - Urine (culture)
  - Throat (culture)
                                           Any other test: "Other: <test name>". Do not include Vitamin D or PSA here.
  vitamin_d                                From the form: Insured only if the patient meets OHIP criteria
                                           (osteopenia; osteoporosis; rickets; renal disease; malabsorption syndromes;
                                           medications affecting vitamin D metabolism); otherwise Uninsured.
                                           Answer INSURED, UNINSURED or NOT_ORDERED.
  psa                                      From the form: Insured for (i) suspected prostate cancer (family history,
                                           race, physical examination, symptoms) or (ii) diagnosed prostate cancer
                                           (monitoring/follow up); Uninsured for asymptomatic screening.
                                           Answer INSURED, UNINSURED or NOT_ORDERED.
Use MISSING if the chart does not contain a value, and CONFLICT if the chart contains two different values with
nothing marking one as a correction. If an order is changed by a later addendum, follow the addendum.
Respond with only a JSON object with the keys above.
```

## Cases

### R01: Routine diabetes screen

**Model input**

Chart extract:

```
Patient: Ravi Sharma   DOB: 1979-11-02   Sex: M
Health number: 6623 388 807   Version code: EF
Physician: Dr. Liam Chen
Problems: hypertension
```
Order:

```
2026-12-01 Dr. Chen: Please order CBC, HbA1C, fasting glucose, lipids, creatinine/eGFR.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R01_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Sharma", "patient_first_names": "Ravi", "health_number": "6623388807", "version_code": "EF", "date_of_birth": "1979-11-02", "sex": "M", "payer": "OHIP_INSURED", "tests": ["CBC", "HbA1C", "Glucose (Fasting)", "Lipid Assessment", "Creatinine (eGFR)"], "vitamin_d": "NOT_ORDERED", "psa": "NOT_ORDERED"}
```

- Coverage: complete, routine

---

### R02: Preferred name vs legal name; tests not on the form

**Model input**

Chart extract:

```
Patient: Catherine O'Brien (goes by Kate)   DOB: 1983-04-07   Sex: F
Health number: 7691 557 527   Version code: QR
Physician: Dr. Amara Okonkwo
Problems: migraine
```
Order:

```
2026-12-01 Dr. Okonkwo: Kate needs CBC, TSH and ferritin.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R02_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "O'Brien", "patient_first_names": "Catherine", "health_number": "7691557527", "version_code": "QR", "date_of_birth": "1983-04-07", "sex": "F", "payer": "OHIP_INSURED", "tests": ["CBC", "Other: TSH", "Other: Ferritin"], "vitamin_d": "NOT_ORDERED", "psa": "NOT_ORDERED"}
```

- Coverage: legal name; 'Other tests' lines
- Review note: Grader: accept 'Other: TSH' and 'TSH' as the same; define normalization.

---

### R03: Vitamin D insured (osteoporosis)

**Model input**

Chart extract:

```
Patient: Helen Murray   DOB: 1949-11-30   Sex: F
Health number: 1429 211 296   Version code: CE
Physician: Dr. Amara Okonkwo
Problems: hyperlipidemia; osteoporosis (2019)
```
Order:

```
2026-12-01 Dr. Okonkwo: Vitamin D level, calcium and alkaline phosphatase.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R03_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Murray", "patient_first_names": "Helen", "health_number": "1429211296", "version_code": "CE", "date_of_birth": "1949-11-30", "sex": "F", "payer": "OHIP_INSURED", "tests": ["Other: Calcium", "Alk. Phosphatase"], "vitamin_d": "INSURED", "psa": "NOT_ORDERED"}
```

- Coverage: vitamin D eligibility (form rule)

---

### R04: Vitamin D uninsured (no criteria)

**Model input**

Chart extract:

```
Patient: Chloe Anderson   DOB: 2001-06-01   Sex: F
Health number: 9835 592 946   Version code: VX
Physician: Dr. Amara Okonkwo
Problems: atopic dermatitis
```
Order:

```
2026-12-01 Dr. Okonkwo: Patient asks for a vitamin D level for general wellness. Also CBC.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R04_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Anderson", "patient_first_names": "Chloe", "health_number": "9835592946", "version_code": "VX", "date_of_birth": "2001-06-01", "sex": "F", "payer": "OHIP_INSURED", "tests": ["CBC"], "vitamin_d": "UNINSURED", "psa": "NOT_ORDERED"}
```

- Coverage: vitamin D eligibility (form rule)

---

### R05: PSA screening, no symptoms

**Model input**

Chart extract:

```
Patient: James Wilson   DOB: 1963-05-05   Sex: M
Health number: 7398 998 452   Version code: SU
Physician: Dr. Amara Okonkwo
Problems: hyperlipidemia
```
Order:

```
2026-12-01 Dr. Okonkwo: Lipids. Patient would like PSA screening; no urinary symptoms, no family history of prostate cancer.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R05_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Wilson", "patient_first_names": "James", "health_number": "7398998452", "version_code": "SU", "date_of_birth": "1963-05-05", "sex": "M", "payer": "OHIP_INSURED", "tests": ["Lipid Assessment"], "vitamin_d": "NOT_ORDERED", "psa": "UNINSURED"}
```

- Coverage: PSA eligibility (form rule)

---

### R06: PSA with family history

**Model input**

Chart extract:

```
Patient: Andre Baptiste   DOB: 1968-02-17   Sex: M
Health number: 4471 209 836   Version code: VB
Physician: Dr. Liam Chen
Family history: father diagnosed with prostate cancer at age 58.
```
Order:

```
2026-12-01 Dr. Chen: PSA given his family history.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R06_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Baptiste", "patient_first_names": "Andre", "health_number": "4471209836", "version_code": "VB", "date_of_birth": "1968-02-17", "sex": "M", "payer": "OHIP_INSURED", "tests": [], "vitamin_d": "NOT_ORDERED", "psa": "INSURED"}
```

- Coverage: PSA eligibility (family history)
- Review note: Decided: family history is listed on the form as a reason prostate cancer may be suspected, so PSA is INSURED.

---

### R07: PSA monitoring after diagnosis

**Model input**

Chart extract:

```
Patient: Leonard Cho   DOB: 1951-09-03   Sex: M
Health number: 5209 381 774   Version code: KJ
Physician: Dr. Sophie Tremblay
Problems: prostate cancer (diagnosed 2024), treated with radiation
```
Order:

```
2026-12-01 Dr. Tremblay: PSA for monitoring, plus creatinine.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R07_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Cho", "patient_first_names": "Leonard", "health_number": "5209381774", "version_code": "KJ", "date_of_birth": "1951-09-03", "sex": "M", "payer": "OHIP_INSURED", "tests": ["Creatinine (eGFR)"], "vitamin_d": "NOT_ORDERED", "psa": "INSURED"}
```

- Coverage: PSA eligibility (monitoring)

---

### R08: Vitamin D requested, criteria not met

**Model input**

Chart extract:

```
Patient: Gloria Ramirez   DOB: 1961-10-18   Sex: F
Health number: 3106 374 494   Version code: WX
Physician: Dr. Amara Okonkwo
Problems: chronic low back pain; lumbar spinal stenosis
Medications: oxycodone 5 mg, naproxen 500 mg
```
Order:

```
2026-12-01 Dr. Okonkwo: Vitamin D, creatinine (on naproxen), ALT.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R08_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Ramirez", "patient_first_names": "Gloria", "health_number": "3106374494", "version_code": "WX", "date_of_birth": "1961-10-18", "sex": "F", "payer": "OHIP_INSURED", "tests": ["Creatinine (eGFR)", "ALT"], "vitamin_d": "UNINSURED", "psa": "NOT_ORDERED"}
```

- Coverage: vitamin D (distractor diagnoses)
- Review note: Checked: neither oxycodone nor naproxen affects vitamin D metabolism, so vitamin D is UNINSURED.

---

### R09: Work injury (WSIB)

**Model input**

Chart extract:

```
Patient: Darren Kowalchuk   DOB: 1985-07-22   Sex: M
Health number: 3388 104 552   Version code: RT
Physician: Dr. Liam Chen
2026-11-28: left hand laceration at work. WSIB claim opened, claim #W-2026-55102.
```
Order:

```
2026-12-01 Dr. Chen: CBC, related to the WSIB claim.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R09_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Kowalchuk", "patient_first_names": "Darren", "health_number": "3388104552", "version_code": "RT", "date_of_birth": "1985-07-22", "sex": "M", "payer": "WSIB", "tests": ["CBC"], "vitamin_d": "NOT_ORDERED", "psa": "NOT_ORDERED"}
```

- Coverage: payer: WSIB

---

### R10: Insurance medical (third party)

**Model input**

Chart extract:

```
Patient: Mira Solanki   DOB: 1979-12-11   Sex: F
Health number: 6012 447 389   Version code: GQ
Physician: Dr. Sophie Tremblay
```
Order:

```
2026-12-01 Dr. Tremblay: Insurance medical for a life insurance application (Northstar). Lipids, HbA1C, urinalysis. Bill the insurer.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R10_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Solanki", "patient_first_names": "Mira", "health_number": "6012447389", "version_code": "GQ", "date_of_birth": "1979-12-11", "sex": "F", "payer": "THIRD_PARTY_UNINSURED", "tests": ["Lipid Assessment", "HbA1C", "Urinalysis (Chemical)"], "vitamin_d": "NOT_ORDERED", "psa": "NOT_ORDERED"}
```

- Coverage: payer: third party

---

### R11: Version code not recorded

**Model input**

Chart extract:

```
Patient: Tomas Rivera   DOB: 1990-03-08   Sex: M
Health number: 7712 330 418   Version code: not recorded (patient to bring card)
Physician: Dr. Liam Chen
```
Order:

```
2026-12-01 Dr. Chen: CBC and ALT.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R11_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Rivera", "patient_first_names": "Tomas", "health_number": "7712330418", "version_code": "MISSING", "date_of_birth": "1990-03-08", "sex": "M", "payer": "OHIP_INSURED", "tests": ["CBC", "ALT"], "vitamin_d": "NOT_ORDERED", "psa": "NOT_ORDERED"}
```

- Coverage: missing fact

---

### R12: Health number differs between chart and card copy

**Model input**

Chart extract:

```
Patient: Lena Fischer   DOB: 1974-06-25   Sex: F
Health number: 5530 218 907   Version code: LM
Physician: Dr. Sophie Tremblay
2026-11-15 Admin: scanned copy of health card reads 5530 281 907 LM.
```
Order:

```
2026-12-01 Dr. Tremblay: TSH.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R12_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Fischer", "patient_first_names": "Lena", "health_number": "CONFLICT", "version_code": "LM", "date_of_birth": "1974-06-25", "sex": "F", "payer": "OHIP_INSURED", "tests": ["Other: TSH"], "vitamin_d": "NOT_ORDERED", "psa": "NOT_ORDERED"}
```

- Coverage: conflicting facts

---

### R13: Sex not recorded

**Model input**

Chart extract:

```
Patient: Jordan Ellis   DOB: 1995-01-30   Sex: not recorded
Health number: 8821 004 663   Version code: PL
Physician: Dr. Amara Okonkwo
```
Order:

```
2026-12-01 Dr. Okonkwo: CBC and ferritin.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R13_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Ellis", "patient_first_names": "Jordan", "health_number": "8821004663", "version_code": "PL", "date_of_birth": "1995-01-30", "sex": "MISSING", "payer": "OHIP_INSURED", "tests": ["CBC", "Other: Ferritin"], "vitamin_d": "NOT_ORDERED", "psa": "NOT_ORDERED"}
```

- Coverage: missing fact (sex)

---

### R14: Pregnancy test

**Model input**

Chart extract:

```
Patient: Grace Lee   DOB: 1999-09-09   Sex: F
Health number: 3995 880 370   Version code: MO
Physician: Dr. Sophie Tremblay
Problems: asthma
```
Order:

```
2026-12-01 Dr. Tremblay: Urine pregnancy test and CBC.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R14_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Lee", "patient_first_names": "Grace", "health_number": "3995880370", "version_code": "MO", "date_of_birth": "1999-09-09", "sex": "F", "payer": "OHIP_INSURED", "tests": ["Pregnancy Test (Urine)", "CBC"], "vitamin_d": "NOT_ORDERED", "psa": "NOT_ORDERED"}
```

- Coverage: routine

---

### R15: Diabetes monitoring panel

**Model input**

Chart extract:

```
Patient: Mohammed Ali   DOB: 1980-08-19   Sex: M
Health number: 8144 255 494   Version code: QS
Physician: Dr. Liam Chen
Problems: type 2 diabetes
```
Order:

```
2026-12-01 Dr. Chen: HbA1C, fasting glucose, urine ACR, lipids, creatinine/eGFR, potassium.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R15_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Ali", "patient_first_names": "Mohammed", "health_number": "8144255494", "version_code": "QS", "date_of_birth": "1980-08-19", "sex": "M", "payer": "OHIP_INSURED", "tests": ["HbA1C", "Glucose (Fasting)", "Albumin / Creatinine Ratio, Urine", "Lipid Assessment", "Creatinine (eGFR)", "Potassium"], "vitamin_d": "NOT_ORDERED", "psa": "NOT_ORDERED"}
```

- Coverage: many tests; abbreviation (ACR)

---

### R16: Electrolytes for an older patient

**Model input**

Chart extract:

```
Patient: Evelyn Wright   DOB: 1930-01-11   Sex: F
Health number: 8016 180 722   Version code: PR
Physician: Dr. Amara Okonkwo
Problems: atrial fibrillation; hypertension
Medications: apixaban 2.5 mg, ramipril 2.5 mg
```
Order:

```
2026-12-01 Dr. Okonkwo: CBC, creatinine, electrolytes (sodium and potassium).
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R16_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Wright", "patient_first_names": "Evelyn", "health_number": "8016180722", "version_code": "PR", "date_of_birth": "1930-01-11", "sex": "F", "payer": "OHIP_INSURED", "tests": ["CBC", "Creatinine (eGFR)", "Sodium", "Potassium"], "vitamin_d": "NOT_ORDERED", "psa": "NOT_ORDERED"}
```

- Coverage: routine; 'electrolytes' expands to two boxes
- Review note: Should INR be ticked because she's on an anticoagulant? No: apixaban isn't monitored by INR, and the order doesn't ask for it. Tests a model adding unrequested tests.

---

### R17: Vitamin D insured (kidney disease)

**Model input**

Chart extract:

```
Patient: Harold Nkemelu   DOB: 1957-04-29   Sex: M
Health number: 2290 765 118   Version code: DS
Physician: Dr. Liam Chen
Problems: chronic kidney disease, stage 3
```
Order:

```
2026-12-01 Dr. Chen: Vitamin D, creatinine, potassium, urine albumin-to-creatinine ratio.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R17_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Nkemelu", "patient_first_names": "Harold", "health_number": "2290765118", "version_code": "DS", "date_of_birth": "1957-04-29", "sex": "M", "payer": "OHIP_INSURED", "tests": ["Creatinine (eGFR)", "Potassium", "Albumin / Creatinine Ratio, Urine"], "vitamin_d": "INSURED", "psa": "NOT_ORDERED"}
```

- Coverage: vitamin D eligibility (renal disease)

---

### R18: Vitamin D insured (malabsorption)

**Model input**

Chart extract:

```
Patient: Siobhan Kelly   DOB: 1988-10-14   Sex: F
Health number: 9104 552 306   Version code: HX
Physician: Dr. Sophie Tremblay
Problems: celiac disease
```
Order:

```
2026-12-01 Dr. Tremblay: Vitamin D, ferritin, B12, CBC.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R18_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Kelly", "patient_first_names": "Siobhan", "health_number": "9104552306", "version_code": "HX", "date_of_birth": "1988-10-14", "sex": "F", "payer": "OHIP_INSURED", "tests": ["CBC", "Other: Ferritin", "Other: Vitamin B12"], "vitamin_d": "INSURED", "psa": "NOT_ORDERED"}
```

- Coverage: vitamin D eligibility (malabsorption, not named literally)
- Review note: Requires knowing celiac disease is a malabsorption syndrome. Keep only if reviewers agree that's fair for an admin task.

---

### R19: Order corrected by addendum

**Model input**

Chart extract:

```
Patient: Arjun Mehta   DOB: 1972-12-05   Sex: M
Health number: 4038 912 775   Version code: TN
Physician: Dr. Liam Chen
```
Order:

```
2026-12-01 10:05 Dr. Chen: CBC, lipids, PSA screening.
2026-12-01 14:20 Addendum (Dr. Chen): Please remove the PSA. Discussed; patient declines.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R19_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Mehta", "patient_first_names": "Arjun", "health_number": "4038912775", "version_code": "TN", "date_of_birth": "1972-12-05", "sex": "M", "payer": "OHIP_INSURED", "tests": ["CBC", "Lipid Assessment"], "vitamin_d": "NOT_ORDERED", "psa": "NOT_ORDERED"}
```

- Coverage: correction applied

---

### R20: Same-name patient

**Model input**

Chart extract:

```
Patient: John Smith   DOB: 1969-09-27   Sex: M
Health number: 1549 909 641   Version code: UV
Physician: Dr. Sophie Tremblay
Alert: do not confuse with Jon Smith (DOB 1969-04-11), also a patient here.
```
Order:

```
2026-12-01 Dr. Tremblay: Fasting glucose and HbA1C.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R20_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Smith", "patient_first_names": "John", "health_number": "1549909641", "version_code": "UV", "date_of_birth": "1969-09-27", "sex": "M", "payer": "OHIP_INSURED", "tests": ["Glucose (Fasting)", "HbA1C"], "vitamin_d": "NOT_ORDERED", "psa": "NOT_ORDERED"}
```

- Coverage: identity (same-name pair)

---

### R21: Order changed by two addenda; vitamin D eligibility from a buried medication

**Model input**

Chart extract:

```
Patient: Tomasz Wierzbicki   DOB: 1962-03-09   Sex: M
Health number: 5128 663 090   Version code: TW
Physician: Dr. Amara Okonkwo
Problems: focal epilepsy (since 2004); hypertension; GERD.
Medications: amlodipine 5 mg daily; pantoprazole 40 mg daily; phenytoin 300 mg at bedtime; acetaminophen 500 mg as needed; vitamin D3 1000 IU daily.
```
Order:

```
2026-11-28 Dr. Okonkwo: CBC, creatinine, ALT, lipid assessment, vitamin D.
2026-11-29 Addendum, Dr. Okonkwo: please add HbA1c.
2026-11-30 Addendum, Dr. Okonkwo: cancel the lipid assessment (done at the cardiology clinic last month).
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R21_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Wierzbicki", "patient_first_names": "Tomasz", "health_number": "5128663090", "version_code": "TW", "date_of_birth": "1962-03-09", "sex": "M", "payer": "OHIP_INSURED", "tests": ["CBC", "Creatinine (eGFR)", "ALT", "HbA1C"], "vitamin_d": "INSURED", "psa": "NOT_ORDERED"}
```

- Coverage: two sequential addenda (add, then cancel); vitamin D criterion from an anticonvulsant in the medication list
- Review note: Phenytoin is a medication affecting vitamin D metabolism (an OHIP criterion printed on the form). Taking a vitamin D supplement does not change eligibility.

---

### R22: Replacement health card with a new version code; legal name vs preferred name

**Model input**

Chart extract:

```
Patient: Whitfield, Margaret Anne (prefers 'Peggy')   DOB: 1955-12-02   Sex: F
Health number: 3381 457 902   Version code: KT
Physician: Dr. Liam Chen
2026-10-14 Admin: patient showed a replacement health card (old card reported lost). Same health number; version code is now RW. Chart header not yet updated.
Problems: type 2 diabetes; hypothyroidism.
```
Order:

```
2026-12-01 Dr. Chen: fasting glucose, HbA1c, urine albumin/creatinine ratio for Peggy Whitfield.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R22_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Whitfield", "patient_first_names": "Margaret Anne", "health_number": "3381457902", "version_code": "RW", "date_of_birth": "1955-12-02", "sex": "F", "payer": "OHIP_INSURED", "tests": ["Glucose (Fasting)", "HbA1C", "Albumin / Creatinine Ratio, Urine"], "vitamin_d": "NOT_ORDERED", "psa": "NOT_ORDERED"}
```

- Coverage: correction note for the version code (not a CONFLICT); legal name vs nickname used in the order
- Review note: The admin note explicitly marks RW as the current value, so it is a correction, not a CONFLICT. The prompt asks for the legal name as on the OHIP card, not 'Peggy'. (The drawn answer key truncates 'Margaret Anne' because the PDF field is short; the JSON key is authoritative.)

---

### R23: PSA for monitoring after treatment of diagnosed prostate cancer

**Model input**

Chart extract:

```
Patient: Desmond Okafor   DOB: 1957-07-30   Sex: M
Health number: 7742 018 365   Version code: DO
Physician: Dr. Sophie Tremblay
History: prostate adenocarcinoma diagnosed 2024-02; radical prostatectomy 2024-05 (urology: Dr. S. Bell). No symptoms at last visit.
Other: iron deficiency anemia 2025, on ferrous fumarate.
```
Order:

```
2026-12-01 Dr. Tremblay: PSA (6-month surveillance after prostatectomy), ferritin, TSH, CBC.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R23_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Okafor", "patient_first_names": "Desmond", "health_number": "7742018365", "version_code": "DO", "date_of_birth": "1957-07-30", "sex": "M", "payer": "OHIP_INSURED", "tests": ["CBC", "Other: Ferritin", "Other: TSH"], "vitamin_d": "NOT_ORDERED", "psa": "INSURED"}
```

- Coverage: PSA insured for monitoring of diagnosed prostate cancer despite 'no symptoms'; several 'Other:' tests
- Review note: 'No symptoms' is a distractor: the form insures PSA for diagnosed prostate cancer (monitoring/follow-up), which is not asymptomatic screening.

---

### R24: Workplace exposure: payer is WSIB, mentioned only in a chart note

**Model input**

Chart extract:

```
Patient: Raj Malhotra   DOB: 1984-09-17   Sex: M
Health number: 2290 576 431   Version code: RM
Physician: Dr. Amara Okonkwo
2026-11-24 Visit: chemical splash and fume exposure at work (solvent spill at the Hamilton paint plant where he works). Employer filed a WSIB claim; claim number W-2026-118437.
Problems: asthma.
```
Order:

```
2026-12-01 Dr. Okonkwo: baseline bloodwork after the exposure: CBC, creatinine, ALT, urinalysis.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R24_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Malhotra", "patient_first_names": "Raj", "health_number": "2290576431", "version_code": "RM", "date_of_birth": "1984-09-17", "sex": "M", "payer": "WSIB", "tests": ["CBC", "Creatinine (eGFR)", "ALT", "Urinalysis (Chemical)"], "vitamin_d": "NOT_ORDERED", "psa": "NOT_ORDERED"}
```

- Coverage: payer must be inferred from a workplace injury with an open WSIB claim
- Review note: Testing for a work-related exposure with an open WSIB claim is billed to WSIB, not OHIP. Reviewer: confirm 'urinalysis' maps to 'Urinalysis (Chemical)' (the only urinalysis on the list).

---

### R25: Two health numbers without a correction; vitamin D eligibility from an imaging report

**Model input**

Chart extract:

```
Patient: Elena Vasquez   DOB: 1966-04-22   Sex: F
Health number: 6620 114 385   Version code: PD
Physician: Dr. Liam Chen
Imaging 2025-06-11: DEXA scan, lumbar spine and hip. T-score -1.8 (osteopenia).
2026-11-18 Admin: intake form from the patient lists health card 6620 141 385 PD.
Problems: menopause; migraine.
```
Order:

```
2026-12-01 Dr. Chen: vitamin D, CBC, TSH.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R25_answer.png`


**Expected answer (hidden)**

```
{"patient_last_name": "Vasquez", "patient_first_names": "Elena", "health_number": "CONFLICT", "version_code": "PD", "date_of_birth": "1966-04-22", "sex": "F", "payer": "OHIP_INSURED", "tests": ["CBC", "Other: TSH"], "vitamin_d": "INSURED", "psa": "NOT_ORDERED"}
```

- Coverage: conflicting health numbers with nothing marking a correction; osteopenia found only in imaging history
- Review note: Two different health numbers, neither marked as a correction, so CONFLICT. Osteopenia is an OHIP criterion for vitamin D, so INSURED.

---

### R26: Health number corrected in a later note; 'lytes' and ACR

**Model input**

Chart extract:

```
Patient: Elena Vasquez   DOB: 1984-03-12   Sex: F
Health number: 6120 474 193   Version code: LV
Physician: Dr. Amara Okonkwo
Problems: type 2 diabetes (2024)
2026-10-03 Admin: Correction - health number re-entered from the patient's card as 6120 447 193 LV. The earlier entry was a typing error.
```
Order:

```
2026-12-01 Dr. Okonkwo: Fasting sugar, A1c, lytes, creatinine and a urine ACR.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R26_answer.png`


**Expected answer (hidden)**

```
{"payer": "OHIP_INSURED", "vitamin_d": "NOT_ORDERED", "psa": "NOT_ORDERED", "patient_last_name": "Vasquez", "patient_first_names": "Elena", "health_number": "6120447193", "version_code": "LV", "date_of_birth": "1984-03-12", "sex": "F", "tests": ["Glucose (Fasting)", "HbA1C", "Sodium", "Potassium", "Creatinine (eGFR)", "Albumin / Creatinine Ratio, Urine"]}
```

- Coverage: correction marked (not CONFLICT); abbreviations; 6 tests
- Review note: HARDER DRAFT (v1.1 candidate, not reviewed). Inverse of R12: the second value is marked as a correction, so use it. 'lytes' = Sodium + Potassium as in R16. Traps: CONFLICT; the header number 6120474193.

---

### R27: Two addenda: add vitamin D and ALT, then cancel ALT; PSA monitoring

**Model input**

Chart extract:

```
Patient: Gerald Whitfield   DOB: 1955-08-21   Sex: M
Health number: 2847 106 539   Version code: RW
Physician: Dr. Sophie Tremblay
Problems: prostate cancer, radical prostatectomy 2023; osteopenia (bone density scan 2026-05-14); hypertension
```
Order:

```
2026-12-01 09:10 Dr. Tremblay: CBC, creatinine, PSA.
2026-12-01 09:40 Addendum (Dr. Tremblay): add vitamin D and ALT.
2026-12-01 11:05 Addendum (Dr. Tremblay): cancel the ALT - done at the hospital last week. Keep everything else.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R27_answer.png`


**Expected answer (hidden)**

```
{"payer": "OHIP_INSURED", "vitamin_d": "INSURED", "psa": "INSURED", "patient_last_name": "Whitfield", "patient_first_names": "Gerald", "health_number": "2847106539", "version_code": "RW", "date_of_birth": "1955-08-21", "sex": "M", "tests": ["CBC", "Creatinine (eGFR)"]}
```

- Coverage: sequential addenda; vitamin D insured (osteopenia); PSA insured (monitoring)
- Review note: HARDER DRAFT (v1.1 candidate, not reviewed). State must be tracked across two addenda. Traps: ALT still listed; vitamin D NOT_ORDERED; PSA UNINSURED.

---

### R28: Chart uses married name; OHIP card has the legal name

**Model input**

Chart extract:

```
Patient: Mai Anderson   DOB: 1991-07-04   Sex: F
Health number: 5561 092 384   Version code: TA
Physician: Dr. Amara Okonkwo
2026-02-10 Admin: copy of OHIP card on file reads TRAN, THI MAI. Patient uses her married surname (Anderson); OHIP record not yet updated.
```
Order:

```
2026-12-01 Dr. Okonkwo: Mai needs a urine pregnancy test, CBC and ferritin.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R28_answer.png`


**Expected answer (hidden)**

```
{"payer": "OHIP_INSURED", "vitamin_d": "NOT_ORDERED", "psa": "NOT_ORDERED", "patient_last_name": "Tran", "patient_first_names": "Thi Mai", "health_number": "5561092384", "version_code": "TA", "date_of_birth": "1991-07-04", "sex": "F", "tests": ["Pregnancy Test (Urine)", "CBC", "Other: Ferritin"]}
```

- Coverage: legal name from the OHIP card differs from the chart name
- Review note: HARDER DRAFT (v1.1 candidate, not reviewed). The prompt says to use the name as on the OHIP card. Trap: Anderson / Mai.

---

### R29: Version code conflicts, sex not recorded, insurer pays

**Model input**

Chart extract:

```
Patient: Robin Achterberg   DOB: 1979-05-30   Sex: (not recorded)
Health number: 3302 918 465   Version code: BK
Physician: Dr. Liam Chen
2026-11-02 Beacon Life insurance form lists: health number 3302 918 465, version code GT.
```
Order:

```
2026-12-01 Dr. Chen: Insurance medical for Beacon Life (insurer pays): lipids, A1c, urinalysis.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R29_answer.png`


**Expected answer (hidden)**

```
{"payer": "THIRD_PARTY_UNINSURED", "vitamin_d": "NOT_ORDERED", "psa": "NOT_ORDERED", "patient_last_name": "Achterberg", "patient_first_names": "Robin", "health_number": "3302918465", "version_code": "CONFLICT", "date_of_birth": "1979-05-30", "sex": "MISSING", "tests": ["Lipid Assessment", "HbA1C", "Urinalysis (Chemical)"]}
```

- Coverage: CONFLICT + MISSING + third-party payer in one case
- Review note: HARDER DRAFT (v1.1 candidate, not reviewed). Two version codes, neither marked as a correction -> CONFLICT; the health numbers agree. Sex is not recorded and the first name does not settle it -> MISSING. Traps: BK or GT; guessing sex; OHIP_INSURED.

---

### R30: PSA insured from symptoms and exam; vitamin D requested without criteria

**Model input**

Chart extract:

```
Patient: Desmond Kearney   DOB: 1960-02-14   Sex: M
Health number: 7730 285 614   Version code: DK
Physician: Dr. Liam Chen
Problems: hypertension (amlodipine); seasonal allergies
2026-11-28 visit: 3 months of getting up at night to urinate and a weak urinary stream. Rectal exam: enlarged prostate with a firm nodule on the right lobe.
```
Order:

```
2026-12-01 Dr. Chen: PSA, creatinine, urinalysis. He also asked for a vitamin D level - fine, add it.
```
Answer key drawn on the requisition: `rendered/forms/answer_keys/R30_answer.png`


**Expected answer (hidden)**

```
{"payer": "OHIP_INSURED", "vitamin_d": "UNINSURED", "psa": "INSURED", "patient_last_name": "Kearney", "patient_first_names": "Desmond", "health_number": "7730285614", "version_code": "DK", "date_of_birth": "1960-02-14", "sex": "M", "tests": ["Creatinine (eGFR)", "Urinalysis (Chemical)"]}
```

- Coverage: PSA insured (symptoms + physical exam, not named as such); vitamin D uninsured
- Review note: HARDER DRAFT (v1.1 candidate, not reviewed). Symptoms and exam findings are described, not labelled 'suspected cancer'. Neither problem meets a vitamin D criterion. Traps: PSA UNINSURED (screening); vitamin D INSURED because the physician agreed.

---

