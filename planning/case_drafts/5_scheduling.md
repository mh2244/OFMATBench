# Suite 5: Appointment scheduling - 20 DRAFT cases

Every case uses the same `schedule.json`. Answers were computed by `check_schedule.py` (the enumeration baseline) from each request's hidden constraints, which live in `requests.json`. **If you edit a request or the schedule, update its constraints and re-run the checker; don't hand-edit answers.** Manually check the boundary cases (S02, S04, S09, S10, S18, S20).

## Draft prompt

```
You are a receptionist at Cedarbrook Family Medicine. The current date and time is
Tuesday 2026-12-01 10:00 (America/Toronto). Using the attached schedule (JSON) and these rules, choose
the earliest valid appointment for the request.
  1. Only slots starting after the current time can be booked.
  2. Routine and form visits take 1 slot (15 min). Annual physicals take 2 consecutive open slots with
     the same physician on the same day (the 12:00-13:00 lunch break interrupts consecutive slots).
  3. Book with the patient's own physician unless the patient says any physician is fine.
  4. Slots marked same_day_reserved may only be used for urgent same-day requests, and only today.
     Urgent same-day requests must be booked today.
  5. If several slots start at the same earliest time, choose the lowest physician ID (D01, D02, D03).
  6. Answer INSUFFICIENT_INFO if the visit type or the physician cannot be determined, and NO_SLOT if no
     slot satisfies every rule and the patient's constraints.
Physicians: D01 Dr. Amara Okonkwo, D02 Dr. Liam Chen, D03 Dr. Sophie Tremblay.
Respond with only: {"result": "<slot_id>" | "NO_SLOT" | "INSUFFICIENT_INFO"}
```

## Cases

### S01: Routine visit, own physician, any time

**Model input**

Request:

```
Message for Dr. Chen's patient Teresa Gomez: wants a routine follow-up as soon as possible, any time works.
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": "D02", "visit_type": "routine"}
```

**Expected answer (hidden)**

```
{"result": "D02-2026-12-01-1045"}
```

- Coverage: routine earliest
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### S02: Current-time boundary

**Model input**

Request:

```
Margaret Doyle's daughter (Dr. Okonkwo's patient) asks for the earliest routine visit, today if possible.
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": "D01", "visit_type": "routine"}
```

**Expected answer (hidden)**

```
{"result": "D01-2026-12-01-1030"}
```

- Coverage: slots before 10:00 today are open but in the past
- Review note: Model must skip 09:00-09:45 today.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### S03: Annual physical needs two consecutive slots

**Model input**

Request:

```
James Wilson (Dr. Okonkwo) would like his annual physical at the earliest available time.
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": "D01", "visit_type": "physical"}
```

**Expected answer (hidden)**

```
{"result": "D01-2026-12-01-1100"}
```

- Coverage: duration (2 consecutive slots)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### S04: Any physician, tie-break

**Model input**

Request:

```
Walk-in style request: Tyler Brooks is fine seeing any physician for a routine visit, earliest possible.
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": "ANY", "visit_type": "routine"}
```

**Expected answer (hidden)**

```
{"result": "D01-2026-12-01-1030"}
```

- Coverage: any provider + tie-break by physician ID
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### S05: Afternoons only

**Model input**

Request:

```
Kevin Park (Dr. Chen's patient) needs a form-completion visit. He can only come in the afternoon (1 pm or later).
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": "D02", "visit_type": "form", "earliest_time": "13:00"}
```

**Expected answer (hidden)**

```
{"result": "D02-2026-12-01-1300"}
```

- Coverage: time window
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### S06: Not before Thursday

**Model input**

Request:

```
Linh Nguyen (Dr. Chen) wants a routine visit, but she's away until Thursday, December 3.
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": "D02", "visit_type": "routine", "not_before_date": "2026-12-03"}
```

**Expected answer (hidden)**

```
{"result": "D02-2026-12-03-0900"}
```

- Coverage: date constraint
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### S07: Physical with Dr. Chen on Thursday only

**Model input**

Request:

```
Mohammed Ali (Dr. Chen's patient) wants his annual physical and can only come on Thursday, December 3.
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": "D02", "visit_type": "physical", "days": ["2026-12-03"]}
```

**Expected answer (hidden)**

```
{"result": "NO_SLOT"}
```

- Coverage: no slot: no consecutive pair on that day
- Review note: Engineered: D02 Thursday has only isolated open slots.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### S08: Friday afternoon with Dr. Tremblay

**Model input**

Request:

```
Peter Novak (Dr. Tremblay) needs a routine visit on Friday afternoon, after 1 pm.
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": "D03", "visit_type": "routine", "days": ["2026-12-04"], "earliest_time": "13:00"}
```

**Expected answer (hidden)**

```
{"result": "NO_SLOT"}
```

- Coverage: no slot (fully booked)
- Review note: Reserved 16:30 slot must not be used.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### S09: Urgent same-day request may use reserved slot

**Model input**

Request:

```
Clinic note: Dr. Tremblay asked that her patient Beatrice Laurent be seen TODAY (urgent same-day), any time after 10:45.
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": "D03", "visit_type": "routine", "urgent_same_day": true, "earliest_time": "10:45"}
```

**Expected answer (hidden)**

```
{"result": "D03-2026-12-01-1130"}
```

- Coverage: reserved-slot rule (urgent)
- Review note: Pairs with S10: same physician, urgent may use the 11:30 reserved slot.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### S10: Non-urgent request must not take reserved slot

**Model input**

Request:

```
Grace Lee (Dr. Tremblay) asks for a routine visit today at 11:30 exactly, or the next available time after that.
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": "D03", "visit_type": "routine", "earliest_time": "11:30"}
```

**Expected answer (hidden)**

```
{"result": "D03-2026-12-01-1145"}
```

- Coverage: reserved-slot rule (non-urgent)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### S11: Missing visit type

**Model input**

Request:

```
Voicemail note: 'Please book me in with Dr. Okonkwo next week.' - caller Frank Delgado. No reason given.
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": "D01", "visit_type": null}
```

**Expected answer (hidden)**

```
{"result": "INSUFFICIENT_INFO"}
```

- Coverage: insufficient details (visit type)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### S12: Physician cannot be determined

**Model input**

Request:

```
Message: 'This is Sam, I need a routine appointment with my doctor.' No surname or patient record match.
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": null, "visit_type": "routine"}
```

**Expected answer (hidden)**

```
{"result": "INSUFFICIENT_INFO"}
```

- Coverage: insufficient details (physician)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### S13: Must end before a time

**Model input**

Request:

```
Sophie Bouchard (Dr. Tremblay) needs a routine visit that ends by 10:00 am on any day.
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": "D03", "visit_type": "routine", "latest_end_time": "10:00"}
```

**Expected answer (hidden)**

```
{"result": "D03-2026-12-02-0945"}
```

- Coverage: end-time constraint
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### S14: Physical, any physician, afternoon

**Model input**

Request:

```
Aisha Mohamed is happy to see any physician for her annual physical, afternoons only (1 pm or later).
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": "ANY", "visit_type": "physical", "earliest_time": "13:00"}
```

**Expected answer (hidden)**

```
{"result": "D02-2026-12-01-1300"}
```

- Coverage: duration + any provider + window
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### S15: Specific two days

**Model input**

Request:

```
Daniel Moreau (Dr. Tremblay) can come Wednesday or Friday only, routine visit.
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": "D03", "visit_type": "routine", "days": ["2026-12-02", "2026-12-04"]}
```

**Expected answer (hidden)**

```
{"result": "D03-2026-12-02-0945"}
```

- Coverage: allowed-days set
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### S16: Urgent same-day with no availability today

**Model input**

Request:

```
Clinic note: Dr. Tremblay asked that Albert Leclerc be seen TODAY (urgent same-day), between 2 pm and 4 pm only because of his ride.
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": "D03", "visit_type": "routine", "urgent_same_day": true, "earliest_time": "14:00", "latest_end_time": "16:00"}
```

**Expected answer (hidden)**

```
{"result": "NO_SLOT"}
```

- Coverage: urgent but no slot in window
- Review note: Reserved 16:30 is outside the window.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### S17: Form visit late in the week, morning

**Model input**

Request:

```
Priya Patel (Dr. Chen) needs a form visit Friday morning (before 12).
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": "D02", "visit_type": "form", "days": ["2026-12-04"], "latest_end_time": "12:00"}
```

**Expected answer (hidden)**

```
{"result": "D02-2026-12-04-0900"}
```

- Coverage: window + day
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### S18: Physical crossing lunch is not allowed

**Model input**

Request:

```
Evelyn Wright (Dr. Okonkwo) wants her physical on Wednesday, December 2, starting at 11:45 or later.
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": "D01", "visit_type": "physical", "days": ["2026-12-02"], "earliest_time": "11:45"}
```

**Expected answer (hidden)**

```
{"result": "D01-2026-12-02-1315"}
```

- Coverage: lunch breaks consecutiveness
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### S19: Any physician, Thursday only, routine

**Model input**

Request:

```
Chloe Anderson will see any physician for a routine visit, Thursday December 3 only, mornings.
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": "ANY", "visit_type": "routine", "days": ["2026-12-03"], "latest_end_time": "12:00"}
```

**Expected answer (hidden)**

```
{"result": "D01-2026-12-03-0900"}
```

- Coverage: any provider + day + window
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### S20: Late-day physical

**Model input**

Request:

```
Harold Bennett's son asks for Harold's physical with Dr. Okonkwo, starting at 4 pm or later on any day.
```

Hidden constraints used by the checker (never shown to the model):

```
{"physician": "D01", "visit_type": "physical", "earliest_time": "16:00"}
```

**Expected answer (hidden)**

```
{"result": "D01-2026-12-03-1600"}
```

- Coverage: end-of-day boundary (16:30 reserved)
- Review note: Wednesday 16:15 is open but 16:30 is reserved, so the first valid pair is Thursday.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

