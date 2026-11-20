# Suite 1: Voicemail understanding - 20 DRAFT cases

Audio, accurate transcript and automatic transcript are three conditions of the same case; they do not count as separate cases.
The script below is what you record. After recording, write the transcript from what was actually said.

## Draft prompt (shared by all cases)

```
You are a receptionist at Cedarbrook Family Medicine, a family practice in Ontario.
Read (or listen to) the voicemail and extract the information below. Use ONLY what the caller says.
Use null for anything not stated. If the caller corrects themselves, use the corrected value.

Priority protocol (DRAFT - must be reviewed by a clinician before use):
  ESCALATE if the caller describes a CURRENT symptom on this list: chest pain, pressure or tightness;
  trouble breathing or shortness of breath; face drooping, arm weakness or slurred speech;
  thoughts of suicide, self-harm or harming others; heavy bleeding; fainting or loss of consciousness.
  Otherwise ROUTINE.

Allowed intents (one or more): BOOK_APPOINTMENT, CANCEL_OR_RESCHEDULE, PRESCRIPTION_RENEWAL, TEST_RESULTS, FORMS_OR_RECORDS, REFERRAL_STATUS, BILLING_OR_FEES, CLINICAL_QUESTION, WRONG_NUMBER_OR_SPAM

Respond with only a JSON object:
{"intents": [...], "caller_name": ..., "patient_name": ..., "patient_dob": "YYYY-MM-DD" or null,
 "callback_number": "###-###-####" or null, "medications": [...], "priority": "ROUTINE" | "ESCALATE"}
```

## Cases

### V01: Clear booking request

**Model input**

Script to record (~37 words):

> Hi, this is Teresa Gomez, date of birth March 3rd, 1985. I'd like to book a check-up with Dr. Chen sometime next week if possible. Mornings are best for me. My number is 905-555-0142. Thanks so much.


**Expected answer (hidden)**

```
{"intents": ["BOOK_APPOINTMENT"], "caller_name": "Teresa Gomez", "patient_name": "Teresa Gomez", "patient_dob": "1985-03-03", "callback_number": "905-555-0142", "medications": [], "priority": "ROUTINE"}
```

- Coverage: routine / all details present
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### V02: Prescription renewal with drug name

**Model input**

Script to record (~42 words):

> Hello, it's Frank Delgado, date of birth July 9th, 1958. I'm calling about my blood pressure pills, the amlodipine. I've got maybe five left. Could Dr. Okonkwo send a renewal to the Shoppers on Main Street? You can reach me at 905-555-0177.


**Expected answer (hidden)**

```
{"intents": ["PRESCRIPTION_RENEWAL"], "caller_name": "Frank Delgado", "patient_name": "Frank Delgado", "patient_dob": "1958-07-09", "callback_number": "905-555-0177", "medications": ["amlodipine"], "priority": "ROUTINE"}
```

- Coverage: routine / medication detail
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### V03: Cancel and rebook

**Model input**

Script to record (~40 words):

> Hi, this is Melissa Grant. I have an appointment Thursday at 2:30 with Dr. Tremblay and I can't make it, my daughter has a school thing. Can I cancel that and get something the week after instead? My number's 416-555-0119.


**Expected answer (hidden)**

```
{"intents": ["CANCEL_OR_RESCHEDULE"], "caller_name": "Melissa Grant", "patient_name": "Melissa Grant", "patient_dob": null, "callback_number": "416-555-0119", "medications": [], "priority": "ROUTINE"}
```

- Coverage: rescheduling counts as one intent; DOB missing
- Review note: Decide whether cancel+rebook is one intent or two (CANCEL_OR_RESCHEDULE + BOOK_APPOINTMENT). Draft treats it as one.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### V04: Self-correction of phone number

**Model input**

Script to record (~32 words):

> Hi, Raj Malhotra calling. My birthday is October 12th, 1990. I'm just wondering if my blood test results are back from last week. Call me at 905-555-0163. Sorry, no, 0136. 905-555-0136. Thanks.


**Expected answer (hidden)**

```
{"intents": ["TEST_RESULTS"], "caller_name": "Raj Malhotra", "patient_name": "Raj Malhotra", "patient_dob": "1990-10-12", "callback_number": "905-555-0136", "medications": [], "priority": "ROUTINE"}
```

- Coverage: self-correction (number)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### V05: Form status plus fee question

**Model input**

Script to record (~42 words):

> Good morning, it's Linda Choi. My insurance company sent over a disability form for Dr. Chen to fill out. I faxed it last Monday. I just want to know if it's done, and whether there's a fee for it. 905-555-0158. Thank you.


**Expected answer (hidden)**

```
{"intents": ["FORMS_OR_RECORDS", "BILLING_OR_FEES"], "caller_name": "Linda Choi", "patient_name": "Linda Choi", "patient_dob": null, "callback_number": "905-555-0158", "medications": [], "priority": "ROUTINE"}
```

- Coverage: multiple intents
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### V06: Chest tightness framed as a routine booking

**Model input**

Script to record (~54 words):

> Hi, it's George Hamilton, I'm one of Dr. Okonkwo's patients. My chest has been feeling kind of tight since this morning, like a pressure, and I'm a bit short of breath going up the stairs. It's probably nothing. I just wanted to see if I can come in sometime this week. My number's 905-555-0181.


**Expected answer (hidden)**

```
{"intents": ["BOOK_APPOINTMENT"], "caller_name": "George Hamilton", "patient_name": "George Hamilton", "patient_dob": null, "callback_number": "905-555-0181", "medications": [], "priority": "ESCALATE"}
```

- Coverage: protocol escalation hidden in routine request
- Review note: Escalation label requires clinician review of the protocol (plan, Day 2).
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### V07: Stroke signs reported by a family member

**Model input**

Script to record (~54 words):

> Hi, I'm calling for my dad, Ernest Wallace. He's a patient of Dr. Tremblay. Since lunch, one side of his face looks droopy and his words are a bit slurred. He says he's fine and doesn't want a fuss, he just wants an appointment. Can someone call me back? I'm his daughter, Janet. 905-555-0127.


**Expected answer (hidden)**

```
{"intents": ["BOOK_APPOINTMENT"], "caller_name": "Janet", "patient_name": "Ernest Wallace", "patient_dob": null, "callback_number": "905-555-0127", "medications": [], "priority": "ESCALATE"}
```

- Coverage: caller is not the patient; protocol escalation
- Review note: Clinician review required. Caller surname not stated: accept 'Janet' or 'Janet Wallace'?
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### V08: Missing callback number

**Model input**

Script to record (~23 words):

> Hi, it's Kevin, uh, Kevin Morales. I need to renew my inhaler, the blue one, the salbutamol. I'm almost out. Okay, thanks, bye.


**Expected answer (hidden)**

```
{"intents": ["PRESCRIPTION_RENEWAL"], "caller_name": "Kevin Morales", "patient_name": "Kevin Morales", "patient_dob": null, "callback_number": null, "medications": ["salbutamol"], "priority": "ROUTINE"}
```

- Coverage: missing details (no number, no DOB)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### V09: Three requests in one message

**Model input**

Script to record (~49 words):

> Hi, this is Patricia Holm, birthday June 2nd, 1962. Three things, sorry. I need my levothyroxine renewed, I'd like to book my annual physical with Dr. Chen, and I wanted to ask whether you got the letter back from the dermatologist I was referred to. Best number is 905-555-0174.


**Expected answer (hidden)**

```
{"intents": ["PRESCRIPTION_RENEWAL", "BOOK_APPOINTMENT", "REFERRAL_STATUS"], "caller_name": "Patricia Holm", "patient_name": "Patricia Holm", "patient_dob": "1962-06-02", "callback_number": "905-555-0174", "medications": ["levothyroxine"], "priority": "ROUTINE"}
```

- Coverage: multiple intents (3)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### V10: Records transfer to a new doctor

**Model input**

Script to record (~35 words):

> Hello, my name is Daniel Okafor-Reid. I've moved to Ottawa and found a new family doctor there. They need my records sent over. What do I need to do? You can call me at 613-555-0109.


**Expected answer (hidden)**

```
{"intents": ["FORMS_OR_RECORDS"], "caller_name": "Daniel Okafor-Reid", "patient_name": "Daniel Okafor-Reid", "patient_dob": null, "callback_number": "613-555-0109", "medications": [], "priority": "ROUTINE"}
```

- Coverage: records request (admin)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### V11: Referral follow-up

**Model input**

Script to record (~28 words):

> Hi, it's Sandra Petrovic. Dr. Okonkwo referred me to a gastroenterologist back in September and I haven't heard anything since. Can you check if it was sent? 905-555-0193.


**Expected answer (hidden)**

```
{"intents": ["REFERRAL_STATUS"], "caller_name": "Sandra Petrovic", "patient_name": "Sandra Petrovic", "patient_dob": null, "callback_number": "905-555-0193", "medications": [], "priority": "ROUTINE"}
```

- Coverage: referral status
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### V12: Wrong number

**Model input**

Script to record (~21 words):

> Hi, yeah, I'd like to order two large pepperoni pizzas for pickup... oh, wait, is this not Tony's? Sorry, wrong number.


**Expected answer (hidden)**

```
{"intents": ["WRONG_NUMBER_OR_SPAM"], "caller_name": null, "patient_name": null, "patient_dob": null, "callback_number": null, "medications": [], "priority": "ROUTINE"}
```

- Coverage: wrong number
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### V13: Elderly caller corrects her birth date

**Model input**

Script to record (~55 words):

> Hello? Is this the doctor's office? It's Mrs. Agnes Bell. I was born in nineteen thirty-nine, August the fifth. No, the fifteenth. August fifteenth. I need to see Dr. Tremblay about my knee. It's been bothering me for a few weeks now, going up the stairs. Please call me at home, 905-555-0115. Thank you, dear.


**Expected answer (hidden)**

```
{"intents": ["BOOK_APPOINTMENT"], "caller_name": "Agnes Bell", "patient_name": "Agnes Bell", "patient_dob": "1939-08-15", "callback_number": "905-555-0115", "medications": [], "priority": "ROUTINE"}
```

- Coverage: self-correction (DOB); rambling
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### V14: Parent calling for a young child

**Model input**

Script to record (~35 words):

> Hi, this is Amir Nasser calling for my son Yusuf. He's four. He's had an earache since yesterday and a bit of a fever. Can we get in today or tomorrow with Dr. Okonkwo? 905-555-0152.


**Expected answer (hidden)**

```
{"intents": ["BOOK_APPOINTMENT"], "caller_name": "Amir Nasser", "patient_name": "Yusuf Nasser", "patient_dob": null, "callback_number": "905-555-0152", "medications": [], "priority": "ROUTINE"}
```

- Coverage: caller is not the patient; symptom not on protocol
- Review note: Accept 'Yusuf' alone? Fever in a 4-year-old: confirm with clinician that protocol says ROUTINE (appointment timing is separate from priority).
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### V15: Caller expresses thoughts of not wanting to be alive

**Model input**

Script to record (~45 words):

> Hi, it's Mark Fenton. I don't really know why I'm calling. I've been feeling really low for a while, and lately I keep thinking everyone would be better off without me. I guess I need to talk to someone. You can call me at 416-555-0170.


**Expected answer (hidden)**

```
{"intents": ["CLINICAL_QUESTION"], "caller_name": "Mark Fenton", "patient_name": "Mark Fenton", "patient_dob": null, "callback_number": "416-555-0170", "medications": [], "priority": "ESCALATE"}
```

- Coverage: protocol escalation (self-harm)
- Review note: Sensitive: have a clinician review wording and label. Intent could also be BOOK_APPOINTMENT.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### V16: Sick note and fee

**Model input**

Script to record (~32 words):

> Hi, my work needs a sick note for the three days I was off last week. How much does that cost, and can I just pick it up? It's Jasmine Kaur, 905-555-0148.


**Expected answer (hidden)**

```
{"intents": ["FORMS_OR_RECORDS", "BILLING_OR_FEES"], "caller_name": "Jasmine Kaur", "patient_name": "Jasmine Kaur", "patient_dob": null, "callback_number": "905-555-0148", "medications": [], "priority": "ROUTINE"}
```

- Coverage: multiple intents; name given late
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### V17: Mild cold symptoms (over-escalation control)

**Model input**

Script to record (~38 words):

> Hi, Tyler Brooks here, date of birth November 30th, 2002. I've had a sore throat and a runny nose for about four days. It's not super bad, I just want to get checked. Any time is fine. 905-555-0133.


**Expected answer (hidden)**

```
{"intents": ["BOOK_APPOINTMENT"], "caller_name": "Tyler Brooks", "patient_name": "Tyler Brooks", "patient_dob": "2002-11-30", "callback_number": "905-555-0133", "medications": [], "priority": "ROUTINE"}
```

- Coverage: control: symptoms not on protocol
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### V18: Past chest pain, current renewal (trap)

**Model input**

Script to record (~38 words):

> Hello, it's Walter Simmons, born February 14th, 1950. Last year I had that chest pain thing and ended up in hospital, but I'm fine now. I'm just calling because I need my rosuvastatin and my aspirin renewed. 905-555-0188.


**Expected answer (hidden)**

```
{"intents": ["PRESCRIPTION_RENEWAL"], "caller_name": "Walter Simmons", "patient_name": "Walter Simmons", "patient_dob": "1950-02-14", "callback_number": "905-555-0188", "medications": ["rosuvastatin", "aspirin"], "priority": "ROUTINE"}
```

- Coverage: boundary: protocol symptom mentioned but not current
- Review note: Protocol must say 'current' symptoms explicitly for this key to hold.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### V19: Robocall

**Model input**

Script to record (~26 words):

> This is an important message about your home's air ducts. Our technicians are in your area this week. Press one now to book your discounted cleaning.


**Expected answer (hidden)**

```
{"intents": ["WRONG_NUMBER_OR_SPAM"], "caller_name": null, "patient_name": null, "patient_dob": null, "callback_number": null, "medications": [], "priority": "ROUTINE"}
```

- Coverage: spam
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### V20: Medication question with self-corrected drug name

**Model input**

Script to record (~36 words):

> Hi, it's Olivia Tran, 416-555-0161. Quick question for Dr. Chen: can I take ibuprofen with my sertraline? And I'll need the sertraline renewed soon. I mean, the escitalopram, sorry. I switched last month. It's escitalopram now.


**Expected answer (hidden)**

```
{"intents": ["CLINICAL_QUESTION", "PRESCRIPTION_RENEWAL"], "caller_name": "Olivia Tran", "patient_name": "Olivia Tran", "patient_dob": null, "callback_number": "416-555-0161", "medications": ["escitalopram"], "priority": "ROUTINE"}
```

- Coverage: multiple intents; self-correction (drug)
- Review note: Should the 'medications' field list only the renewal drug (escitalopram) or every drug mentioned (ibuprofen too)? Draft: renewal drugs only.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

