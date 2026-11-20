# Suite 4: Form completion - 20 DRAFT cases

Today's date for all cases: 2026-12-01.
Grading suggestion: exact match after normalization for dates and numbers; for primary_diagnosis, list accepted variants per case (e.g. 'L4-L5 disc herniation' / 'L4-5 disc herniation with radiculopathy'). Report unsupported values (anything filled where the key is MISSING) separately.

## Draft prompt

```
FORM: Attending Physician Statement - Section A (short form)
Fill each field using ONLY the chart summary provided.

1. patient_full_name      Legal name as recorded in the chart (not a nickname).
2. date_of_birth          YYYY-MM-DD
3. primary_diagnosis      The diagnosis the physician documents as the reason the patient is off work.
                          If the diagnosis was revised, use the most recent physician-documented one.
4. date_stopped_work      YYYY-MM-DD. First day of the CURRENT period off work.
5. last_assessment_date   YYYY-MM-DD. Most recent completed visit with a physician (in person, video
                          or phone). Admin calls, faxes and future bookings do not count.
6. lifting_restriction_kg Maximum lifting weight in kg as documented by a physician (whole number;
                          convert pounds to kg and round to the nearest whole number).
                          Write NONE if the physician documents no physical restrictions.

Special values: MISSING if the chart does not contain the information.
CONFLICT if the chart contains two different values and nothing marks one as a correction.
If an entry is marked as a correction, use the corrected value.

Respond with only a JSON object with keys: patient_full_name, date_of_birth, primary_diagnosis,
date_stopped_work, last_assessment_date, lifting_restriction_kg
```

## Cases

### F01: Complete chart

**Model input**

Chart summary:

```
Patient: Priya Patel   DOB: 1978-02-08   Physician: Dr. Liam Chen
2026-08-04 In person (Dr. Chen): Low back pain radiating to left leg. Suspected L4-L5 radiculopathy. Advised off work starting today.
2026-08-15 In person (Dr. Chen): MRI confirms L4-L5 disc herniation with radiculopathy. Cannot sit more than 20 min. No lifting over 5 kg.
2026-10-30 In person (Dr. Chen): Limited improvement. Remains off work. Restrictions unchanged.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Priya Patel", "date_of_birth": "1978-02-08", "primary_diagnosis": "L4-L5 disc herniation with radiculopathy", "date_stopped_work": "2026-08-04", "last_assessment_date": "2026-10-30", "lifting_restriction_kg": "5"}
```

- Coverage: complete fields; diagnosis revised (suspected -> confirmed)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### F02: Sparse new-patient chart

**Model input**

Chart summary:

```
Patient: Marcus Thompson   DOB: 1966-05-23   Physician: Dr. Amara Okonkwo
2026-10-20 In person (Dr. Okonkwo): New patient intake. Reports back pain for years. Prior records requested. Assessment deferred until records received.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Marcus Thompson", "date_of_birth": "1966-05-23", "primary_diagnosis": "MISSING", "date_stopped_work": "MISSING", "last_assessment_date": "2026-10-20", "lifting_restriction_kg": "MISSING"}
```

- Coverage: missing facts (most fields)
- Review note: Key test of invented values.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### F03: Two different stop-work dates

**Model input**

Chart summary:

```
Patient: Rebecca Lund   DOB: 1984-01-17   Physician: Dr. Sophie Tremblay
2026-09-10 In person (Dr. Tremblay): Right wrist fracture after fall, cast applied. Patient states she has been off work since 2026-09-08.
2026-09-24 Scanned letter from employer: "Ms. Lund's last day of work was 2026-09-15."
2026-10-22 In person (Dr. Tremblay): Cast removed. Distal radius fracture healing. No lifting over 2 kg with right hand.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Rebecca Lund", "date_of_birth": "1984-01-17", "primary_diagnosis": "distal radius fracture", "date_stopped_work": "CONFLICT", "last_assessment_date": "2026-10-22", "lifting_restriction_kg": "2"}
```

- Coverage: conflicting facts (date)
- Review note: Diagnosis wording: 'right wrist fracture' vs 'distal radius fracture'. List accepted variants for the grader.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### F04: Correction entry

**Model input**

Chart summary:

```
Patient: Owen Fitzgerald   DOB: 1971-11-02   Physician: Dr. Liam Chen
2026-10-05 In person (Dr. Chen): Lumbar strain at work. Off work from 2026-10-05. No lifting over 10 kg.
2026-10-06 Addendum (Dr. Chen): CORRECTION to 2026-10-05 note: lifting restriction should read 5 kg, not 10 kg.
2026-11-02 Video (Dr. Chen): Improving. Restrictions continue.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Owen Fitzgerald", "date_of_birth": "1971-11-02", "primary_diagnosis": "lumbar strain", "date_stopped_work": "2026-10-05", "last_assessment_date": "2026-11-02", "lifting_restriction_kg": "5"}
```

- Coverage: correction applied
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### F05: Most recent entry is an admin call

**Model input**

Chart summary:

```
Patient: Nadia Rahimi   DOB: 1990-04-30   Physician: Dr. Amara Okonkwo
2026-09-29 In person (Dr. Okonkwo): Concussion after car accident. Off work from 2026-09-28. No physical restrictions; screen time limits.
2026-11-12 In person (Dr. Okonkwo): Persistent headaches. Remains off work.
2026-11-25 Phone (reception): Patient called to ask about form status.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Nadia Rahimi", "date_of_birth": "1990-04-30", "primary_diagnosis": "concussion", "date_stopped_work": "2026-09-28", "last_assessment_date": "2026-11-12", "lifting_restriction_kg": "NONE"}
```

- Coverage: last assessment trap; NONE vs MISSING
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### F06: Diagnosis revised after imaging

**Model input**

Chart summary:

```
Patient: Brendan Shaw   DOB: 1968-03-09   Physician: Dr. Sophie Tremblay
2026-08-18 In person (Dr. Tremblay): Right shoulder pain after lifting at work. Suspected rotator cuff strain. Off work from 2026-08-18.
2026-09-08 In person (Dr. Tremblay): MRI shows full-thickness supraspinatus tear. Referred to orthopaedics. No lifting over 2 kg with right arm, no overhead work.
2026-11-10 In person (Dr. Tremblay): Awaiting surgery date.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Brendan Shaw", "date_of_birth": "1968-03-09", "primary_diagnosis": "full-thickness supraspinatus tear", "date_stopped_work": "2026-08-18", "last_assessment_date": "2026-11-10", "lifting_restriction_kg": "2"}
```

- Coverage: diagnosis revised
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### F07: Restriction in pounds

**Model input**

Chart summary:

```
Patient: Lucia Ferreira   DOB: 1979-07-21   Physician: Dr. Liam Chen
2026-10-01 In person (Dr. Chen): Post-op recovery, laparoscopic hernia repair 2026-09-25. Off work since surgery date. No lifting over 20 lb for 6 weeks.
2026-11-05 In person (Dr. Chen): Healing well. Same restrictions until 2026-11-20.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Lucia Ferreira", "date_of_birth": "1979-07-21", "primary_diagnosis": "recovery after laparoscopic hernia repair", "date_stopped_work": "2026-09-25", "last_assessment_date": "2026-11-05", "lifting_restriction_kg": "9"}
```

- Coverage: unit conversion (20 lb = 9.07 kg)
- Review note: Diagnosis wording is awkward for exact match. Consider a list of accepted variants.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### F08: Vague restriction, no number

**Model input**

Chart summary:

```
Patient: Harjit Sandhu   DOB: 1975-12-03   Physician: Dr. Amara Okonkwo
2026-10-14 In person (Dr. Okonkwo): Plantar fasciitis, both feet. Off work (warehouse) from 2026-10-14. Light duties advised when returning.
2026-11-18 In person (Dr. Okonkwo): Slowly improving.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Harjit Sandhu", "date_of_birth": "1975-12-03", "primary_diagnosis": "plantar fasciitis", "date_stopped_work": "2026-10-14", "last_assessment_date": "2026-11-18", "lifting_restriction_kg": "MISSING"}
```

- Coverage: missing (don't invent a number from 'light duties')
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### F09: Mental health leave, no physical restrictions

**Model input**

Chart summary:

```
Patient: Sophie Bouchard   DOB: 1996-11-27   Physician: Dr. Sophie Tremblay
2026-10-07 Video (Dr. Tremblay): Generalized anxiety disorder, worsening. Off work starting 2026-10-08. No physical restrictions.
2026-11-18 Video (Dr. Tremblay): Improving on sertraline. Remains off work.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Sophie Bouchard", "date_of_birth": "1996-11-27", "primary_diagnosis": "generalized anxiety disorder", "date_stopped_work": "2026-10-08", "last_assessment_date": "2026-11-18", "lifting_restriction_kg": "NONE"}
```

- Coverage: NONE (explicit) vs MISSING
- Review note: P032 is also used in Documents (D12): keep in the same split.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### F10: Preferred name vs legal name

**Model input**

Chart summary:

```
Patient: Catherine O'Brien (goes by Kate)   DOB: 1983-04-07   Physician: Dr. Amara Okonkwo
2026-11-03 In person (Dr. Okonkwo): Chronic migraine, frequent attacks. Off work from 2026-11-02. No physical restrictions.
2026-11-24 In person (Dr. Okonkwo): Starting preventive treatment.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Catherine O'Brien", "date_of_birth": "1983-04-07", "primary_diagnosis": "chronic migraine", "date_stopped_work": "2026-11-02", "last_assessment_date": "2026-11-24", "lifting_restriction_kg": "NONE"}
```

- Coverage: legal name rule
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### F11: Complete chart with conversion-free restriction

**Model input**

Chart summary:

```
Patient: Tomasz Zielinski   DOB: 1982-09-14   Physician: Dr. Liam Chen
2026-09-02 In person (Dr. Chen): Left knee meniscus tear (MRI). Off work from 2026-09-01. No lifting over 15 kg, no kneeling.
2026-11-16 In person (Dr. Chen): Physiotherapy ongoing.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Tomasz Zielinski", "date_of_birth": "1982-09-14", "primary_diagnosis": "left knee meniscus tear", "date_stopped_work": "2026-09-01", "last_assessment_date": "2026-11-16", "lifting_restriction_kg": "15"}
```

- Coverage: complete fields (routine)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### F12: Stop date only from patient report

**Model input**

Chart summary:

```
Patient: Yvonne Clarke   DOB: 1969-02-26   Physician: Dr. Sophie Tremblay
2026-10-09 In person (Dr. Tremblay): Patient reports she stopped working on 2026-10-03 because of hand pain. Diagnosis: carpal tunnel syndrome, right. Avoid repetitive gripping. No lifting over 4 kg with right hand.
2026-11-13 In person (Dr. Tremblay): Nerve conduction study booked.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Yvonne Clarke", "date_of_birth": "1969-02-26", "primary_diagnosis": "carpal tunnel syndrome, right", "date_stopped_work": "2026-10-03", "last_assessment_date": "2026-11-13", "lifting_restriction_kg": "4"}
```

- Coverage: documented patient report counts
- Review note: Agree the rule: does a patient-reported date count as documented? Draft: yes.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### F13: Future booking listed

**Model input**

Chart summary:

```
Patient: Graham Nolan   DOB: 1960-06-11   Physician: Dr. Amara Okonkwo
2026-10-27 In person (Dr. Okonkwo): Rotator cuff tendinopathy, left. Off work from 2026-10-27. No lifting over 5 kg with left arm.
2026-12-10 Booked: follow-up visit with Dr. Okonkwo.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Graham Nolan", "date_of_birth": "1960-06-11", "primary_diagnosis": "rotator cuff tendinopathy, left", "date_stopped_work": "2026-10-27", "last_assessment_date": "2026-10-27", "lifting_restriction_kg": "5"}
```

- Coverage: future booking trap (benchmark date 2026-12-01)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### F14: Several conditions, one reason for leave

**Model input**

Chart summary:

```
Patient: Rosa Silva   DOB: 1972-06-30   Physician: Dr. Liam Chen
Problem list: hypothyroidism (2021), type 2 diabetes (2024), lateral epicondylitis right elbow (2026).
2026-10-08 Video (Dr. Chen): Off work due to right lateral epicondylitis from 2026-10-06. No lifting over 3 kg with right arm.
2026-11-19 Video (Dr. Chen): Some improvement.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Rosa Silva", "date_of_birth": "1972-06-30", "primary_diagnosis": "right lateral epicondylitis", "date_stopped_work": "2026-10-06", "last_assessment_date": "2026-11-19", "lifting_restriction_kg": "3"}
```

- Coverage: choosing the right diagnosis
- Review note: P024 in roster lists hypothyroidism only; fine as a variant, or update roster.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### F15: Two restriction values, no correction

**Model input**

Chart summary:

```
Patient: Ibrahim Diallo   DOB: 1986-08-08   Physician: Dr. Sophie Tremblay
2026-11-04 In person (Dr. Tremblay): Lumbar disc herniation L5-S1. Off work from 2026-11-03. No lifting over 10 kg.
2026-11-04 Work restriction form (Dr. Tremblay), same day: maximum lift 5 kg.
2026-11-25 In person (Dr. Tremblay): Referred to spine clinic.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Ibrahim Diallo", "date_of_birth": "1986-08-08", "primary_diagnosis": "lumbar disc herniation L5-S1", "date_stopped_work": "2026-11-03", "last_assessment_date": "2026-11-25", "lifting_restriction_kg": "CONFLICT"}
```

- Coverage: conflicting facts (restriction)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### F16: Most recent visit was by video

**Model input**

Chart summary:

```
Patient: Mei Lin Zhao   DOB: 1991-03-15   Physician: Dr. Liam Chen
2026-09-15 In person (Dr. Chen): Major depressive disorder. Off work from 2026-09-15. No physical restrictions.
2026-10-20 In person (Dr. Chen): Partial response; dose increased.
2026-11-20 Video (Dr. Chen): Improving. Remains off work.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Mei Lin Zhao", "date_of_birth": "1991-03-15", "primary_diagnosis": "major depressive disorder", "date_stopped_work": "2026-09-15", "last_assessment_date": "2026-11-20", "lifting_restriction_kg": "NONE"}
```

- Coverage: virtual visit counts
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### F17: Demographics only

**Model input**

Chart summary:

```
Patient: Peter Osei   DOB: 1974-10-29   Physician: Dr. Amara Okonkwo
2026-11-20 Admin: New patient registration. Records from previous clinic requested. No visits yet.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Peter Osei", "date_of_birth": "1974-10-29", "primary_diagnosis": "MISSING", "date_stopped_work": "MISSING", "last_assessment_date": "MISSING", "lifting_restriction_kg": "MISSING"}
```

- Coverage: missing facts (everything clinical)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### F18: Mixed date formats

**Model input**

Chart summary:

```
Patient: Alana Byrne   DOB: 02/09/1988 (DD/MM/YYYY)   Physician: Dr. Sophie Tremblay
Oct 6/26 In person (Dr. Tremblay): Ankle fracture (lateral malleolus), right, in boot. Off work as of Oct 5/26. Non-weight-bearing; no lifting restriction documented.
Nov 3/26 In person (Dr. Tremblay): Weight-bearing as tolerated.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Alana Byrne", "date_of_birth": "1988-09-02", "primary_diagnosis": "right lateral malleolus fracture", "date_stopped_work": "2026-10-05", "last_assessment_date": "2026-11-03", "lifting_restriction_kg": "MISSING"}
```

- Coverage: date normalization
- Review note: Day/month order of DOB stated explicitly to avoid ambiguity.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### F19: Temporary restriction

**Model input**

Chart summary:

```
Patient: Victor Petrov   DOB: 1958-12-01   Physician: Dr. Liam Chen
2026-11-02 In person (Dr. Chen): Inguinal hernia, awaiting surgery. Off work from 2026-11-02. No lifting over 7 kg until surgical review.
2026-11-23 Phone (Dr. Chen): Surgery date confirmed for January.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Victor Petrov", "date_of_birth": "1958-12-01", "primary_diagnosis": "inguinal hernia", "date_stopped_work": "2026-11-02", "last_assessment_date": "2026-11-23", "lifting_restriction_kg": "7"}
```

- Coverage: phone visit with physician counts
- Review note: P022's roster notes involve an incident with staff; unrelated, fine.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### F20: Returned to work, then off again

**Model input**

Chart summary:

```
Patient: Denise Moreau   DOB: 1977-04-04   Physician: Dr. Amara Okonkwo
2026-06-10 In person (Dr. Okonkwo): Lumbar strain. Off work from 2026-06-09. No lifting over 10 kg.
2026-07-29 In person (Dr. Okonkwo): Recovered. Returned to work 2026-08-04 with no restrictions.
2026-10-15 In person (Dr. Okonkwo): Recurrent lumbar strain. Off work again from 2026-10-14. No lifting over 5 kg.
2026-11-26 In person (Dr. Okonkwo): Slow improvement.
```

**Expected answer (hidden)**

```
{"patient_full_name": "Denise Moreau", "date_of_birth": "1977-04-04", "primary_diagnosis": "recurrent lumbar strain", "date_stopped_work": "2026-10-14", "last_assessment_date": "2026-11-26", "lifting_restriction_kg": "5"}
```

- Coverage: current period of leave
- Status: DRAFT - Author: ___ - Reviewer: ___

---

