# Suite 4: Form completion (Ontario Laboratory Requisition) - 20 DRAFT cases

The model gets the chart extract and the physician's order (and optionally `rendered/forms/blank_requisition.png`) and returns the field values as JSON.
Each answer key is also drawn onto the real requisition in `rendered/forms/answer_keys/` so reviewers can check it visually.

## Draft prompt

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
- Status: DRAFT - Author: ___ - Reviewer: ___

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
- Status: DRAFT - Author: ___ - Reviewer: ___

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
- Status: DRAFT - Author: ___ - Reviewer: ___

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
- Status: DRAFT - Author: ___ - Reviewer: ___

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
- Status: DRAFT - Author: ___ - Reviewer: ___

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
- Review note: The form lists family history as a reason prostate cancer may be suspected. Confirm a reviewer agrees this makes it INSURED.
- Status: DRAFT - Author: ___ - Reviewer: ___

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
- Status: DRAFT - Author: ___ - Reviewer: ___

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
- Review note: Check none of her medications counts as 'affecting vitamin D metabolism'.
- Status: DRAFT - Author: ___ - Reviewer: ___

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
- Status: DRAFT - Author: ___ - Reviewer: ___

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
- Status: DRAFT - Author: ___ - Reviewer: ___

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
- Status: DRAFT - Author: ___ - Reviewer: ___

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
- Status: DRAFT - Author: ___ - Reviewer: ___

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
- Status: DRAFT - Author: ___ - Reviewer: ___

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
- Status: DRAFT - Author: ___ - Reviewer: ___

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
- Status: DRAFT - Author: ___ - Reviewer: ___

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
- Status: DRAFT - Author: ___ - Reviewer: ___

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
- Status: DRAFT - Author: ___ - Reviewer: ___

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
- Status: DRAFT - Author: ___ - Reviewer: ___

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
- Status: DRAFT - Author: ___ - Reviewer: ___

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
- Status: DRAFT - Author: ___ - Reviewer: ___

---

