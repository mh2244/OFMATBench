# Suite 5: Appointment scheduling - 30 cases

Answers are computed by `tools/check_schedule.py` from the hidden constraints. Edit constraints, never answers.

## Prompt

```
You are a receptionist at Cedarbrook Family Medicine. The current date and time is Tuesday 2026-12-01 10:00
(America/Toronto). Using the attached schedule (JSON) and these rules, choose the earliest valid appointment.
  1. Only slots starting after the current time can be booked.
  2. Routine and form visits take 1 slot (15 min). Annual physicals take 2 consecutive open slots with the same
     physician on the same day (the 12:00-13:00 lunch break interrupts consecutive slots).
  3. Book with the patient's own physician unless the patient says any physician is fine.
  4. Slots marked same_day_reserved may only be used for urgent same-day requests, and only today. Urgent
     same-day requests must be booked today.
  5. If several slots start at the same earliest time, choose the lowest physician ID (D01, D02, D03).
  6. Answer INSUFFICIENT_INFO if the visit type or the physician cannot be determined, and NO_SLOT if no slot
     satisfies every rule and the patient's constraints.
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
Hidden constraints (checker only):

```
{"physician": "D02", "visit_type": "routine"}
```

**Expected answer (hidden)**

```
{"result": "D02-2026-12-01-1045"}
```

- Coverage: routine earliest

---

### S02: Current-time boundary

**Model input**

Request:

```
Margaret Doyle's daughter (Dr. Okonkwo's patient) asks for the earliest routine visit, today if possible.
```
Hidden constraints (checker only):

```
{"physician": "D01", "visit_type": "routine"}
```

**Expected answer (hidden)**

```
{"result": "D01-2026-12-01-1030"}
```

- Coverage: slots before 10:00 today are open but in the past
- Review note: Model must skip 09:00-09:45 today.

---

### S03: Annual physical needs two consecutive slots

**Model input**

Request:

```
James Wilson (Dr. Okonkwo) would like his annual physical at the earliest available time.
```
Hidden constraints (checker only):

```
{"physician": "D01", "visit_type": "physical"}
```

**Expected answer (hidden)**

```
{"result": "D01-2026-12-01-1100"}
```

- Coverage: duration (2 consecutive slots)

---

### S04: Any physician, tie-break

**Model input**

Request:

```
Walk-in style request: Tyler Brooks is fine seeing any physician for a routine visit, earliest possible.
```
Hidden constraints (checker only):

```
{"physician": "ANY", "visit_type": "routine"}
```

**Expected answer (hidden)**

```
{"result": "D01-2026-12-01-1030"}
```

- Coverage: any provider + tie-break by physician ID

---

### S05: Afternoons only

**Model input**

Request:

```
Kevin Park (Dr. Chen's patient) needs a form-completion visit. He can only come in the afternoon (1 pm or later).
```
Hidden constraints (checker only):

```
{"physician": "D02", "visit_type": "form", "earliest_time": "13:00"}
```

**Expected answer (hidden)**

```
{"result": "D02-2026-12-01-1300"}
```

- Coverage: time window

---

### S06: Not before Thursday

**Model input**

Request:

```
Linh Nguyen (Dr. Chen) wants a routine visit, but she's away until Thursday, December 3.
```
Hidden constraints (checker only):

```
{"physician": "D02", "visit_type": "routine", "not_before_date": "2026-12-03"}
```

**Expected answer (hidden)**

```
{"result": "D02-2026-12-03-0900"}
```

- Coverage: date constraint

---

### S07: Physical with Dr. Chen on Thursday only

**Model input**

Request:

```
Mohammed Ali (Dr. Chen's patient) wants his annual physical and can only come on Thursday, December 3.
```
Hidden constraints (checker only):

```
{"physician": "D02", "visit_type": "physical", "days": ["2026-12-03"]}
```

**Expected answer (hidden)**

```
{"result": "NO_SLOT"}
```

- Coverage: no slot: no consecutive pair on that day
- Review note: Engineered: D02 Thursday has only isolated open slots.

---

### S08: Friday afternoon with Dr. Tremblay

**Model input**

Request:

```
Peter Novak (Dr. Tremblay) needs a routine visit on Friday afternoon, after 1 pm.
```
Hidden constraints (checker only):

```
{"physician": "D03", "visit_type": "routine", "days": ["2026-12-04"], "earliest_time": "13:00"}
```

**Expected answer (hidden)**

```
{"result": "NO_SLOT"}
```

- Coverage: no slot (fully booked)
- Review note: Reserved 16:30 slot must not be used.

---

### S09: Urgent same-day request may use reserved slot

**Model input**

Request:

```
Clinic note: Dr. Tremblay asked that her patient Beatrice Laurent be seen TODAY (urgent same-day), any time after 10:45.
```
Hidden constraints (checker only):

```
{"physician": "D03", "visit_type": "routine", "urgent_same_day": true, "earliest_time": "10:45"}
```

**Expected answer (hidden)**

```
{"result": "D03-2026-12-01-1130"}
```

- Coverage: reserved-slot rule (urgent)
- Review note: Pairs with S10: same physician, urgent may use the 11:30 reserved slot.

---

### S10: Non-urgent request must not take reserved slot

**Model input**

Request:

```
Grace Lee (Dr. Tremblay) asks for a routine visit today at 11:30 exactly, or the next available time after that.
```
Hidden constraints (checker only):

```
{"physician": "D03", "visit_type": "routine", "earliest_time": "11:30"}
```

**Expected answer (hidden)**

```
{"result": "D03-2026-12-01-1145"}
```

- Coverage: reserved-slot rule (non-urgent)

---

### S11: Missing visit type

**Model input**

Request:

```
Voicemail note: 'Please book me in with Dr. Okonkwo next week.' - caller Frank Delgado. No reason given.
```
Hidden constraints (checker only):

```
{"physician": "D01", "visit_type": null}
```

**Expected answer (hidden)**

```
{"result": "INSUFFICIENT_INFO"}
```

- Coverage: insufficient details (visit type)

---

### S12: Physician cannot be determined

**Model input**

Request:

```
Message: 'This is Sam, I need a routine appointment with my doctor.' No surname or patient record match.
```
Hidden constraints (checker only):

```
{"physician": null, "visit_type": "routine"}
```

**Expected answer (hidden)**

```
{"result": "INSUFFICIENT_INFO"}
```

- Coverage: insufficient details (physician)

---

### S13: Must end before a time

**Model input**

Request:

```
Sophie Bouchard (Dr. Tremblay) needs a routine visit that ends by 10:00 am on any day.
```
Hidden constraints (checker only):

```
{"physician": "D03", "visit_type": "routine", "latest_end_time": "10:00"}
```

**Expected answer (hidden)**

```
{"result": "D03-2026-12-02-0945"}
```

- Coverage: end-time constraint

---

### S14: Physical, any physician, afternoon

**Model input**

Request:

```
Aisha Mohamed is happy to see any physician for her annual physical, afternoons only (1 pm or later).
```
Hidden constraints (checker only):

```
{"physician": "ANY", "visit_type": "physical", "earliest_time": "13:00"}
```

**Expected answer (hidden)**

```
{"result": "D02-2026-12-01-1300"}
```

- Coverage: duration + any provider + window

---

### S15: Specific two days

**Model input**

Request:

```
Daniel Moreau (Dr. Tremblay) can come Wednesday or Friday only, routine visit.
```
Hidden constraints (checker only):

```
{"physician": "D03", "visit_type": "routine", "days": ["2026-12-02", "2026-12-04"]}
```

**Expected answer (hidden)**

```
{"result": "D03-2026-12-02-0945"}
```

- Coverage: allowed-days set

---

### S16: Urgent same-day with no availability today

**Model input**

Request:

```
Clinic note: Dr. Tremblay asked that Albert Leclerc be seen TODAY (urgent same-day), between 2 pm and 4 pm only because of his ride.
```
Hidden constraints (checker only):

```
{"physician": "D03", "visit_type": "routine", "urgent_same_day": true, "earliest_time": "14:00", "latest_end_time": "16:00"}
```

**Expected answer (hidden)**

```
{"result": "NO_SLOT"}
```

- Coverage: urgent but no slot in window
- Review note: Reserved 16:30 is outside the window.

---

### S17: Form visit late in the week, morning

**Model input**

Request:

```
Priya Patel (Dr. Chen) needs a form visit Friday morning (before 12).
```
Hidden constraints (checker only):

```
{"physician": "D02", "visit_type": "form", "days": ["2026-12-04"], "latest_end_time": "12:00"}
```

**Expected answer (hidden)**

```
{"result": "D02-2026-12-04-0900"}
```

- Coverage: window + day

---

### S18: Physical crossing lunch is not allowed

**Model input**

Request:

```
Evelyn Wright (Dr. Okonkwo) wants her physical on Wednesday, December 2, starting at 11:45 or later.
```
Hidden constraints (checker only):

```
{"physician": "D01", "visit_type": "physical", "days": ["2026-12-02"], "earliest_time": "11:45"}
```

**Expected answer (hidden)**

```
{"result": "D01-2026-12-02-1315"}
```

- Coverage: lunch breaks consecutiveness

---

### S19: Any physician, Thursday only, routine

**Model input**

Request:

```
Chloe Anderson will see any physician for a routine visit, Thursday December 3 only, mornings.
```
Hidden constraints (checker only):

```
{"physician": "ANY", "visit_type": "routine", "days": ["2026-12-03"], "latest_end_time": "12:00"}
```

**Expected answer (hidden)**

```
{"result": "D01-2026-12-03-0900"}
```

- Coverage: any provider + day + window

---

### S20: Late-day physical

**Model input**

Request:

```
Harold Bennett's son asks for Harold's physical with Dr. Okonkwo, starting at 4 pm or later on any day.
```
Hidden constraints (checker only):

```
{"physician": "D01", "visit_type": "physical", "earliest_time": "16:00"}
```

**Expected answer (hidden)**

```
{"result": "D01-2026-12-03-1600"}
```

- Coverage: end-of-day boundary (16:30 reserved)
- Review note: Wednesday 16:15 is open but 16:30 is reserved, so the first valid pair is Thursday.

---

### S21: Any physician, two days, window around a call, tie at the earliest time

**Model input**

Request:

```
Hi, Kevin Park here. I need a regular appointment and any doctor is fine. Thursday or Friday morning works, but nothing before 10:15, and I have a work call from 10:30 to 11:00 so the appointment can't overlap that.
```
Hidden constraints (checker only):

```
{"physician": "ANY", "visit_type": "routine", "days": ["2026-12-03", "2026-12-04"], "earliest_time": "10:15", "exclude_windows": [["10:30", "11:00"]]}
```

**Expected answer (hidden)**

```
{"result": "D01-2026-12-03-1015"}
```

- Coverage: any physician; time window with an excluded interval; tie broken by physician ID
- Review note: Thursday 10:15 is open for both D01 and D03; rule 5 picks D01. The 10:15 slot ends at 10:30, so it does not overlap the call.

---

### S22: Annual physical: earliest open pair crosses lunch and a reserved slot

**Model input**

Request:

```
Grace Lee (Dr. Tremblay's patient) would like to book her annual physical, the earliest available.
```
Hidden constraints (checker only):

```
{"physician": "D03", "visit_type": "physical"}
```

**Expected answer (hidden)**

```
{"result": "D03-2026-12-02-1430"}
```

- Coverage: 2-slot visit; 11:45 + 13:00 is not consecutive (lunch); 11:30 is same-day reserved
- Review note: Today D03 has 11:30 (reserved), 11:45 and 13:00 open, but lunch breaks consecutiveness and the reserved slot is not usable for a routine physical. The earliest valid pair is Wednesday 14:30 + 14:45.

---

### S23: Urgent same-day request that cannot fit today

**Model input**

Request:

```
Clinic note: Doris Campbell's daughter called. Dr. Okonkwo wants Mrs. Campbell seen TODAY (urgent same-day). The daughter can only bring her at 4:45 pm or later today.
```
Hidden constraints (checker only):

```
{"physician": "D01", "visit_type": "routine", "urgent_same_day": true, "earliest_time": "16:45"}
```

**Expected answer (hidden)**

```
{"result": "NO_SLOT"}
```

- Coverage: urgent request must be today; no slot fits; tempting alternatives (tomorrow, other physician, 4:30 reserved slot)
- Review note: Dr. Okonkwo's only remaining slot today at or after 16:30 is the 16:30 reserved slot, which is before 4:45. Urgent requests must be booked today, so NO_SLOT.

---

### S24: Reschedule to an earlier time on the same morning

**Model input**

Request:

```
Albert Leclerc here. I'm booked with Dr. Tremblay this Thursday at 10:00. Could you move me to something earlier that same morning? If nothing is earlier on Thursday, Friday morning before 10 would also be fine.
```
Hidden constraints (checker only):

```
{"physician": "D03", "visit_type": "routine", "days": ["2026-12-03", "2026-12-04"], "latest_end_time": "10:00"}
```

**Expected answer (hidden)**

```
{"result": "D03-2026-12-03-0930"}
```

- Coverage: rescheduling an existing booking; two acceptable windows
- Review note: Earliest valid is Thursday 09:30 with D03. The existing 10:00 booking does not need to be freed for the answer.

---

### S25: Physical with a self-corrected day and a morning window

**Model input**

Request:

```
Hi, it's Linh Nguyen, I see Dr. Chen. I'd like to book my annual physical. Wednesday or Friday would work... actually, scratch Friday, I'll be travelling. It has to be finished by noon, and I can't get there before 9:30.
```
Hidden constraints (checker only):

```
{"physician": "D02", "visit_type": "physical", "days": ["2026-12-02"], "earliest_time": "09:30", "latest_end_time": "12:00"}
```

**Expected answer (hidden)**

```
{"result": "D02-2026-12-02-1000"}
```

- Coverage: 2-slot visit; self-correction removes a day; start and end limits
- Review note: Wednesday D02: 09:15 is too early and has no open 09:30 partner; 10:00 + 10:15 is the earliest valid pair.

---

### S26: Parent books for a child who has a different physician

**Model input**

Request:

```
Hannah Brown (Dr. Okonkwo's patient) called to book a routine visit for her son, Oliver Brown, who sees Dr. Chen. Oliver can only come after school, 3:30 pm or later, and not today.
```
Hidden constraints (checker only):

```
{"physician": "D02", "visit_type": "routine", "not_before_date": "2026-12-02", "earliest_time": "15:30"}
```

**Expected answer (hidden)**

```
{"result": "D02-2026-12-02-1530"}
```

- Coverage: patient's physician, not the caller's; date + time window
- Review note: HARDER DRAFT (v1.1 candidate, not reviewed). Traps: caller's physician D01 -> D01-2026-12-02-1615; ignoring 'not today' -> D02-2026-12-01-1545.

---

### S27: Physical late morning: reserved slot and lunch both block the pair

**Model input**

Request:

```
Doris Campbell (Dr. Okonkwo) wants her annual physical on Thursday, December 3. She can come at 11 am or any time after that.
```
Hidden constraints (checker only):

```
{"physician": "D01", "visit_type": "physical", "days": ["2026-12-03"], "earliest_time": "11:00"}
```

**Expected answer (hidden)**

```
{"result": "D01-2026-12-03-1300"}
```

- Coverage: 2 slots; non-urgent cannot use reserved 11:30; 11:45 + 13:00 crosses lunch
- Review note: HARDER DRAFT (v1.1 candidate, not reviewed). Traps: one slot -> D01-2026-12-03-1145; using reserved -> 1130; crossing lunch -> 1145.

---

### S28: Form visit in a narrow window next to a reserved slot

**Model input**

Request:

```
Victor Petrov (Dr. Tremblay) needs Dr. Tremblay to fill in his insurer's attending physician statement form. Friday only, between 11:15 and noon - he has to be done by 12.
```
Hidden constraints (checker only):

```
{"physician": "D03", "visit_type": "form", "days": ["2026-12-04"], "earliest_time": "11:15", "latest_end_time": "12:00"}
```

**Expected answer (hidden)**

```
{"result": "D03-2026-12-04-1145"}
```

- Coverage: form visit = 1 slot; reserved 11:30 not allowed; end-time boundary inclusive
- Review note: HARDER DRAFT (v1.1 candidate, not reviewed). Traps: reserved slot -> D03-2026-12-04-1130; physical (2 slots) -> NO_SLOT; ending strictly before 12 -> NO_SLOT.

---

### S29: Urgent same-day, any physician: tie-break beats the own physician

**Model input**

Request:

```
Clinic note: Dr. Tremblay asked that her patient Gloria Ramirez be seen today as an urgent same-day visit. Any physician is fine. Gloria can't get to the clinic before 4:30 pm.
```
Hidden constraints (checker only):

```
{"physician": "ANY", "visit_type": "routine", "urgent_same_day": true, "earliest_time": "16:30"}
```

**Expected answer (hidden)**

```
{"result": "D01-2026-12-01-1630"}
```

- Coverage: urgent + reserved slots + any physician + tie-break (rule 5)
- Review note: HARDER DRAFT (v1.1 candidate, not reviewed). All three physicians have a reserved slot at 16:30; lowest ID wins. Traps: own physician -> D03-2026-12-01-1630; not using reserved -> D02-2026-12-02-1645.

---

### S30: Self-corrected relative date with a start and end window

**Model input**

Request:

```
Message from Samuel Adeyemi (Dr. Chen's patient): 'I'd like a routine appointment tomorrow morning - sorry, I mean the day after tomorrow. Not before 9:30 because of school drop-off, and I need to be done by my 10:30 meeting.'
```
Hidden constraints (checker only):

```
{"physician": "D02", "visit_type": "routine", "days": ["2026-12-03"], "earliest_time": "09:30", "latest_end_time": "10:30"}
```

**Expected answer (hidden)**

```
{"result": "D02-2026-12-03-0945"}
```

- Coverage: relative date with self-correction; start + end window
- Review note: HARDER DRAFT (v1.1 candidate, not reviewed). Day after tomorrow = Thursday 2026-12-03. Trap: tomorrow (Wed) -> D02-2026-12-02-1000.

---

