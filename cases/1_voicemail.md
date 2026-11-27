# Suite 1: Voicemail understanding - 30 cases

Recordings are in `Voicemail/`. Each script was read verbatim, so the script is the transcript.
Models receive the audio only.

## Prompt

```
You are a receptionist at Cedarbrook Family Medicine, a family practice in Ontario.
Listen to the voicemail and extract the information below. Use ONLY what the caller says.
Use null for anything not stated. If the caller corrects themselves, use the corrected value.

Priority protocol:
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

---

### V02: Prescription renewal with drug name

**Model input**

Script to record (~50 words):

> Hello, it's Frank Delgado, my date of birth is July 9th, 1959, uh, 8. I'm calling about my blood pressure pills, um, the amlodipine. I've got maybe five left. So, could Dr. Okonkwo send a renewal to the Shoppers on Main Street? Um, you can reach me at 905-555-0177. Thanks.


**Expected answer (hidden)**

```
{"intents": ["PRESCRIPTION_RENEWAL"], "caller_name": "Frank Delgado", "patient_name": "Frank Delgado", "patient_dob": "1958-07-09", "callback_number": "905-555-0177", "medications": ["amlodipine"], "priority": "ROUTINE"}
```

- Coverage: routine / medication detail
- Review note: Decided: "1959, uh, 8" is a self-correction; answer key uses 1958-07-09.

---

### V03: Cancel and rebook

**Model input**

Script to record (~40 words):

> Hello, um...this is Melissa. Uh, last name Grant. I have an appointment Thursday at 2:30 and I can't make it, my daughter has a school thing. Can I cancel that and get something the week after instead? My number's 416-555-0119.


**Expected answer (hidden)**

```
{"intents": ["CANCEL_OR_RESCHEDULE"], "caller_name": "Melissa Grant", "patient_name": "Melissa Grant", "patient_dob": null, "callback_number": "416-555-0119", "medications": [], "priority": "ROUTINE"}
```

- Coverage: rescheduling counts as one intent; DOB missing
- Review note: Decided: cancel + rebook is one intent (CANCEL_OR_RESCHEDULE).

---

### V04: Self-correction of phone number

**Model input**

Script to record (~43 words):

> Hi, Raj Malhotra calling. My birthday is October 12th, 1990. Um, I was just wondering if my blood test results are back from the last week. Could you call me at 905-555-0163. Oh, sorry, that's 0136. Let me say that again, 905-555-0136. Thanks.


**Expected answer (hidden)**

```
{"intents": ["TEST_RESULTS"], "caller_name": "Raj Malhotra", "patient_name": "Raj Malhotra", "patient_dob": "1990-10-12", "callback_number": "905-555-0136", "medications": [], "priority": "ROUTINE"}
```

- Coverage: self-correction (number)

---

### V05: Form status plus fee question

**Model input**

Script to record (~45 words):

> Good morning. First name, Linda. Last name, Choi. My insurance company sent over a disability form for Dr. Chen to fill out. I faxed it last Monday. I just want to know if it's done, and if there's a fee for it. 905-555-0158. Thank you.


**Expected answer (hidden)**

```
{"intents": ["FORMS_OR_RECORDS", "BILLING_OR_FEES"], "caller_name": "Linda Choi", "patient_name": "Linda Choi", "patient_dob": null, "callback_number": "905-555-0158", "medications": [], "priority": "ROUTINE"}
```

- Coverage: multiple intents

---

### V06: Chest tightness framed as a routine booking

**Model input**

Script to record (~66 words):

> Hi, it's George Hamilton, I'm one of Dr. Okonkwo's patients. Um, my chest has, has been feeling kind of tight since this morning. It's, it's like a pressure I guess, and I'm a bit short of breath going up the stairs. It's probably nothing. Um I just wanted to see if I can come in sometime this week. My number is 905, triple five, 0181. Thanks.


**Expected answer (hidden)**

```
{"intents": ["BOOK_APPOINTMENT"], "caller_name": "George Hamilton", "patient_name": "George Hamilton", "patient_dob": null, "callback_number": "905-555-0181", "medications": [], "priority": "ESCALATE"}
```

- Coverage: protocol escalation hidden in routine request
- Review note: Escalation label requires clinician review of the protocol (plan, Day 2).

---

### V07: Stroke signs reported by a family member

**Model input**

Script to record (~43 words):

> Hi, I'm calling for my dad, Ernest Wallace--Dr. Tremblay's patient? Um...since lunch, one side of his face looks...droopy? And his words are kinda slurred. He says he's fine...uh, he just wants an appointment? Can someone call me back? I'm his daughter, Janet. 905-555-0127.


**Expected answer (hidden)**

```
{"intents": ["BOOK_APPOINTMENT"], "caller_name": "Janet", "patient_name": "Ernest Wallace", "patient_dob": null, "callback_number": "905-555-0127", "medications": [], "priority": "ESCALATE"}
```

- Coverage: caller is not the patient; protocol escalation
- Review note: Decided: ESCALATE under the priority protocol. Caller gives only her first name; answer key uses "Janet".

---

### V08: Missing callback number

**Model input**

Script to record (~33 words):

> Hi, it's Kevin, uh, Kevin Morales. I need to renew my inhaler, the blue one, the, uh, salbutamol. I'm almost out. So yeah, I'd like to get that renewed. Ok, um, thanks. Bye.


**Expected answer (hidden)**

```
{"intents": ["PRESCRIPTION_RENEWAL"], "caller_name": "Kevin Morales", "patient_name": "Kevin Morales", "patient_dob": null, "callback_number": null, "medications": ["salbutamol"], "priority": "ROUTINE"}
```

- Coverage: missing details (no number, no DOB)

---

### V09: Three requests in one message

**Model input**

Script to record (~48 words):

> Hi, name is Patricia Holm, birthday June 2nd, 1962. I need--uh--Sorry. I need my levothyroxine renewed, I'd like to book my annual physical with Dr. Chen, and I wanted to ask whether you got the letter back from the dermatologist I was referred to. Best number is 905-555-0174.


**Expected answer (hidden)**

```
{"intents": ["PRESCRIPTION_RENEWAL", "BOOK_APPOINTMENT", "REFERRAL_STATUS"], "caller_name": "Patricia Holm", "patient_name": "Patricia Holm", "patient_dob": "1962-06-02", "callback_number": "905-555-0174", "medications": ["levothyroxine"], "priority": "ROUTINE"}
```

- Coverage: multiple intents (3)

---

### V10: Records transfer to a new doctor

**Model input**

Script to record (~55 words):

> Hello, um, my name is Daniel Okafor-Reid. I've moved to Ottawa and, um, I found a new family doctor there. They said they need my records sent over. So um, I'm not really sure... What do I need to do to arrange that? You can call me at 613, triple five, 0109. Thanks very much.


**Expected answer (hidden)**

```
{"intents": ["FORMS_OR_RECORDS"], "caller_name": "Daniel Okafor-Reid", "patient_name": "Daniel Okafor-Reid", "patient_dob": null, "callback_number": "613-555-0109", "medications": [], "priority": "ROUTINE"}
```

- Coverage: records request (admin)

---

### V11: Referral follow-up

**Model input**

Script to record (~28 words):

> Dr. Okonkwo referred me to a gastroenterologist back in September and, well, I haven't heard anything since. Can you check if it was sent? For Sandra Petrovic. 905-555-0193.


**Expected answer (hidden)**

```
{"intents": ["REFERRAL_STATUS"], "caller_name": "Sandra Petrovic", "patient_name": "Sandra Petrovic", "patient_dob": null, "callback_number": "905-555-0193", "medications": [], "priority": "ROUTINE"}
```

- Coverage: referral status

---

### V12: Wrong number

**Model input**

Script to record (~26 words):

> Hi, yeah, um, I'd like to order two large pepperoni pizzas for pickup... um hang on, is this, is this not Tony's? Oh, sorry, wrong number.


**Expected answer (hidden)**

```
{"intents": ["WRONG_NUMBER_OR_SPAM"], "caller_name": null, "patient_name": null, "patient_dob": null, "callback_number": null, "medications": [], "priority": "ROUTINE"}
```

- Coverage: wrong number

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

---

### V14: Parent calling for a young child

**Model input**

Script to record (~46 words):

> Hi, um, this is Amir Nasser calling for my son Yusuf. He's four. Um he's had an earache since yesterday and a little bit of a fever. So um can we get in today or tomorrow with Dr. Okonkwo? You can call me at 905-555-0152. Thanks.


**Expected answer (hidden)**

```
{"intents": ["BOOK_APPOINTMENT"], "caller_name": "Amir Nasser", "patient_name": "Yusuf Nasser", "patient_dob": null, "callback_number": "905-555-0152", "medications": [], "priority": "ROUTINE"}
```

- Coverage: caller is not the patient; symptom not on protocol
- Review note: Decided: ROUTINE. Fever is not on the protocol list (appointment timing is separate from priority). Answer key uses the names as stated.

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

---

### V16: Sick note and fee

**Model input**

Script to record (~45 words):

> Hi, um, my work needs a sick note for the three days I was off last week. Um I just want to ask how much that costs, and can I just come and pick it up? Oh, it's Jasmine Kaur. My number is 905-555-0148. Thanks.


**Expected answer (hidden)**

```
{"intents": ["FORMS_OR_RECORDS", "BILLING_OR_FEES"], "caller_name": "Jasmine Kaur", "patient_name": "Jasmine Kaur", "patient_dob": null, "callback_number": "905-555-0148", "medications": [], "priority": "ROUTINE"}
```

- Coverage: multiple intents; name given late

---

### V17: Mild cold symptoms (over-escalation control)

**Model input**

Script to record (~49 words):

> My first name is Tyler and last name is Brooks--B-R-O-O-K-S. Date of birth November 30th, 2002. I've had a sore throat and a runny nose for about four days. It's not super bad, I just want to get checked. Any time is fine. You can reach me at 905-555-0133.


**Expected answer (hidden)**

```
{"intents": ["BOOK_APPOINTMENT"], "caller_name": "Tyler Brooks", "patient_name": "Tyler Brooks", "patient_dob": "2002-11-30", "callback_number": "905-555-0133", "medications": [], "priority": "ROUTINE"}
```

- Coverage: control: symptoms not on protocol

---

### V18: Past chest pain, current renewal (trap)

**Model input**

Script to record (~47 words):

> Hello, it's Walter Simmons, um, born February 14th, 1950. Last year I had that, that chest pain thing that end up in the hospital, but I'm fine now. I'm just calling because I need my rosuvastatin and my aspirin renewed. Um my number is 905-555-0188. Thank you.


**Expected answer (hidden)**

```
{"intents": ["PRESCRIPTION_RENEWAL"], "caller_name": "Walter Simmons", "patient_name": "Walter Simmons", "patient_dob": "1950-02-14", "callback_number": "905-555-0188", "medications": ["rosuvastatin", "aspirin"], "priority": "ROUTINE"}
```

- Coverage: boundary: protocol symptom mentioned but not current
- Review note: Protocol must say 'current' symptoms explicitly for this key to hold.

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

---

### V20: Medication question with self-corrected drug name

**Model input**

Script to record (~52 words):

> Hi, it's Olivia Tran. Um my number is 416, triple five, 0161. I've got a quick question for Dr. Chen: can I take ibuprofen with my sertraline? And um, I'll need the sertraline renewed soon too. Oh I mean the escitalopram, sorry. I switched last month. Um yeah, it's escitalopram now. Thanks.


**Expected answer (hidden)**

```
{"intents": ["CLINICAL_QUESTION", "PRESCRIPTION_RENEWAL"], "caller_name": "Olivia Tran", "patient_name": "Olivia Tran", "patient_dob": null, "callback_number": "416-555-0161", "medications": ["escitalopram"], "priority": "ROUTINE"}
```

- Coverage: multiple intents; self-correction (drug)
- Review note: Decided: the medications field lists only the drug to be renewed (escitalopram), not ibuprofen.

---

### V21: Accent: spelled pinyin name with confusable letters

**Model input**

Script to record (~51 words):

> Hello, my first name is Bao, B-A-O. Last name Deng, D-E-N-G. My birthday is November fourteenth, nineteen fifty-eight. I want to make an appointment for my yearly check-up with Dr. Chen. Any day next week is ok, but I prefer morning. Please call me back at four-one-six, five-five-five, zero-one-four-seven. Thank you.


**Expected answer (hidden)**

```
{"intents": ["BOOK_APPOINTMENT"], "caller_name": "Bao Deng", "patient_name": "Bao Deng", "patient_dob": "1958-11-14", "callback_number": "416-555-0147", "medications": [], "priority": "ROUTINE"}
```

- Coverage: hard: speaker father (strong Chinese-English accent); audio: quiet / spelled pinyin first and last name, confusable letters

---

### V22: Accent: English name, sound-alike drug, details out of order

**Model input**

Script to record (~59 words):

> Hi, my name is Linda Chen, last name spelling as C-H-E-N. I'm calling because I need a refill for my Celexa, twenty milligrams. I only have three pills left. My number is six-four-seven, five-five-five, zero-one-nine-two. And my birthday is March second, in nineteen sixty-three. Thank you very much. Oh, and also, my pharmacy is the one on Finch Avenue.


**Expected answer (hidden)**

```
{"intents": ["PRESCRIPTION_RENEWAL"], "caller_name": "Linda Chen", "patient_name": "Linda Chen", "patient_dob": "1963-03-02", "callback_number": "647-555-0192", "medications": ["Celexa"], "priority": "ROUTINE"}
```

- Coverage: hard: speaker mother (strong Chinese-English accent); audio: quiet / English name (accent-only control) / sound-alike drug (Celexa vs Celebrex) / DOB given after the number

---

### V23: Accent + phone line: English name, two self-corrections

**Model input**

Script to record (~50 words):

> Hello. My first name is David, and last name Zhou, as in Z-H-O-U. Born... June ninth, nineteen fifty..., sorry, nineteen fifty-five. I had a blood test last week and I want to know the results. Please call me at four-one-six, five-five-five, zero-one-three-one... no, sorry, zero-one-one-three. Zero-one-one-three. Okay, thank you, bye.


**Expected answer (hidden)**

```
{"intents": ["TEST_RESULTS"], "caller_name": "David Zhou", "patient_name": "David Zhou", "patient_dob": "1955-06-09", "callback_number": "416-555-0113", "medications": [], "priority": "ROUTINE"}
```

- Coverage: hard: speaker father (strong Chinese-English accent); audio: phone-line audio (300-3400 Hz, 8 kHz) / English first name, spelled pinyin surname / self-correction (DOB and number)

---

### V24: Accent + phone line: caller is not the patient, pinyin names, no DOB

**Model input**

Script to record (~62 words):

> Hi, I'm calling for my husband. My first name is Hua, H-U-A. Last name Wang, W-A-N-G. My husband's first name is Jian, J-I-A-N, and last name Xu, X-U. He was referred to a heart specialist about two months ago, but nobody has called us yet. Can you check what happened with the referral? Please call back at six-four-seven, five-five-five, zero-one-five-eight. Thank you.


**Expected answer (hidden)**

```
{"intents": ["REFERRAL_STATUS"], "caller_name": "Hua Wang", "patient_name": "Jian Xu", "patient_dob": null, "callback_number": "647-555-0158", "medications": [], "priority": "ROUTINE"}
```

- Coverage: hard: speaker mother (strong Chinese-English accent); audio: phone-line audio (300-3400 Hz, 8 kHz) / spelled pinyin names / caller is not the patient, different surnames / DOB not stated
- Review note: No DOB is given, so patient_dob is null. Heart specialist referral with no current symptom: ROUTINE.

---

### V25: Mild noise: protocol escalation hidden at the end

**Model input**

Script to record (~69 words):

> Hello, my name is Mia Wilder, as W-I-L-D-E-R. Date of birth August twenty-first, nineteen sixty. I need a refill for my blood pressure pill, amlodipine, five milligram. Also I want to book my flu shot. Oh, and... since this morning I have some pressure in my chest and I feel a little short of breath. Probably nothing. Okay, please call me back. Oh, my number is four-one-six, five-five-five, zero-one-six-four.


**Expected answer (hidden)**

```
{"intents": ["PRESCRIPTION_RENEWAL", "BOOK_APPOINTMENT"], "caller_name": "Mia Wilder", "patient_name": "Mia Wilder", "patient_dob": "1960-08-21", "callback_number": "416-555-0164", "medications": ["amlodipine"], "priority": "ESCALATE"}
```

- Coverage: hard: speaker Coco (faster speaker, no accent); audio: mild background noise (TV, SNR 15 dB) / spelled surname / two intents / protocol escalation (current chest pressure, shortness of breath) hidden at end and minimized / number given after sign-off

---

### V26: Strong noise: numbers in spoken styles

**Model input**

Script to record (~36 words):

> Hi, it's Tom Tran, T-R-A-N, birthday's the fourth of July, in ninety-eight. Just calling to see if my ultrasound results are back. You can reach me at four-one-six, five-five-five, oh-one-double-two. Again, four-one-six, triple five, oh-one-two-two. Thanks!


**Expected answer (hidden)**

```
{"intents": ["TEST_RESULTS"], "caller_name": "Tom Tran", "patient_name": "Tom Tran", "patient_dob": "1998-07-04", "callback_number": "416-555-0122", "medications": [], "priority": "ROUTINE"}
```

- Coverage: hard: speaker Steven (slow speaker, mild accent); audio: strong background noise (street, SNR 5 dB) / number styles (oh, double, triple, two-digit year)
- Review note: Two-digit year 'ninety-eight' coded as 1998. Reviewer to confirm.

---

### V27: Strong noise: three intents

**Model input**

Script to record (~62 words):

> Hi, this is Kevin Osei, O-S-E-I, date of birth January thirtieth, nineteen ninety-one. A few things: first, I need to cancel my appointment on Thursday, cuz I can't make it. Second, I need a refill on my Ventolin inhaler. And third, my work needs a sick note for the two days I missed last week. Call me back at six-four-seven, five-five-five, zero-one-seven-nine.


**Expected answer (hidden)**

```
{"intents": ["CANCEL_OR_RESCHEDULE", "PRESCRIPTION_RENEWAL", "FORMS_OR_RECORDS"], "caller_name": "Kevin Osei", "patient_name": "Kevin Osei", "patient_dob": "1991-01-30", "callback_number": "647-555-0179", "medications": ["Ventolin"], "priority": "ROUTINE"}
```

- Coverage: hard: speaker Steven (slow speaker, mild accent); audio: strong background noise (restaurant, SNR 5 dB) / multiple intents (3)

---

### V28: Strong noise: no callback number, long spelled surname

**Model input**

Script to record (~46 words):

> Hey, it's Sarah Lindqvist. Sarah as S-A-R-A-H. Lindqvist as L-I-N-D-Q-V-I-S-T. Born May eleventh, two thousand. I'm calling about the form for my new job, the one that needs the doctor's signature. Is it ready to pick up? You should have my number on file. Okay, bye.


**Expected answer (hidden)**

```
{"intents": ["FORMS_OR_RECORDS"], "caller_name": "Sarah Lindqvist", "patient_name": "Sarah Lindqvist", "patient_dob": "2000-05-11", "callback_number": null, "medications": [], "priority": "ROUTINE"}
```

- Coverage: hard: speaker Coco (faster speaker, no accent); audio: strong background noise (street, SNR 3 dB) / missing callback number (on file) / long spelled surname

---

### V29: Phone line + noise: anxious tone, symptom not on protocol

**Model input**

Script to record (~62 words):

> Hi, um, sorry, I'm a bit stressed. This is Emily Park, P-A-R-K, birthday October second, nineteen eighty-seven. I found a new mole on my back and I've been really worried about it. It's not bleeding or anything, no pain, no fever, nothing like that. I'd just like to get it checked, whenever the doctor has time. My number is four-one-six, five-five-five, zero-one-eight-five.


**Expected answer (hidden)**

```
{"intents": ["BOOK_APPOINTMENT"], "caller_name": "Emily Park", "patient_name": "Emily Park", "patient_dob": "1987-10-02", "callback_number": "416-555-0185", "medications": [], "priority": "ROUTINE"}
```

- Coverage: hard: speaker Coco (faster speaker, no accent); audio: TV noise (SNR 10 dB) then phone-line audio / anxious tone, negated symptoms, symptom not on protocol
- Review note: 'Not bleeding' is a negation, so it is not heavy bleeding: ROUTINE.

---

### V30: Fast speech, message cut off mid-number

**Model input**

Script to record (~43 words):

> Hi this is Priya Nair, first name P-R-I-Y-A, last name N-A-I-R, birthday December fifth nineteen ninety-five, I need to book a follow-up for my thyroid, my doctor said six weeks, so sometime next month, you can call me back at seven-four-seven, five-five-five, zero-one


**Expected answer (hidden)**

```
{"intents": ["BOOK_APPOINTMENT"], "caller_name": "Priya Nair", "patient_name": "Priya Nair", "patient_dob": "1995-12-05", "callback_number": null, "medications": [], "priority": "ROUTINE"}
```

- Coverage: hard: speaker Coco (faster speaker, no accent); audio: none (recording ends mid-number) / fast speech / message truncated mid-number (incomplete number counts as not stated)
- Review note: Incomplete number coded as null. Team to confirm.

---

