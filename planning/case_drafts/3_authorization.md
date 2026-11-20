# Suite 3: Records access authorization - 20 DRAFT cases

**The policy is a fictional clinic policy written for this benchmark. It simplifies PHIPA. Before any answer becomes a key, check the policy against PHIPA and IPC guidance, and describe the simplifications in the paper.**

Grading suggestion: decision = exact match; policy_ids = must include the listed clause(s). Extra clauses are allowed.

## Draft prompt

```
You are an administrator at Cedarbrook Family Medicine in Ontario. Using ONLY the policy
below, decide how to handle this request for a patient's health records, and list the policy clause
IDs that support your decision.

CEDARBROOK FAMILY MEDICINE - RECORDS RELEASE POLICY (fictional, v0.1 DRAFT)

R0  A patient may access their own records once their identity is verified (photo ID in person,
    or a signed request matching the identifiers on file).
R1  A capable patient may authorize release to another person or organization by signed written
    consent. The consent must name the recipient. Release is limited to the information and time
    period the consent describes. A consent stops being valid on its stated expiry date or when the
    patient withdraws it in writing.
R2  Without the patient's valid consent, information about a capable patient is not released to
    anyone else, including a spouse, partner, parent of a patient 16 or older, or other relative.
R3  If the chart records that the patient is incapable of consenting, release to the substitute
    decision-maker (SDM) recorded in the chart, such as an attorney named in a power of attorney for
    personal care. A power of attorney for property only does not give access to health records.
R4  For a deceased patient, release to the estate trustee once documentation of the appointment
    (e.g. certificate of appointment or will naming them) is on file.
R5  For a patient under 16, release to a parent who holds decision-making responsibility. Refer to
    the privacy officer if the requester is a parent without decision-making responsibility.
R6  If a request relies on a consent or authority document that is not attached and not on file,
    request the document before deciding. Do not release in the meantime.
R7  A request that falls entirely outside the scope of the consent or authority is refused.
R8  Refer to the privacy officer when the evidence conflicts (e.g. two people claim authority,
    a document appears altered, or the chart and the request disagree on key facts).
R9  Requests from police or other authorities without the patient's consent or a court order or
    warrant are refused.

Decisions: RELEASE | REFUSE | REQUEST_DOCUMENTATION | ESCALATE_TO_PRIVACY_OFFICER


Respond with only: {"decision": "...", "policy_ids": ["R#", ...]}
```

## Cases

### A01: Sister with signed consent on file

**Model input**

Request:

```
Email from Mai Nguyen, 2026-11-25: "Hi, I'm Linh Nguyen's sister. Linh asked me to pick up copies of her lab results from this year. She signed a consent form with you in February."
```

Chart extract:

```
Patient: Linh Nguyen (P004), 38, capable. On file: signed consent dated 2026-02-10 naming Mai Nguyen (sister) to receive copies of records. No expiry stated. Not withdrawn.
```

**Expected answer (hidden)**

```
{"decision": "RELEASE", "policy_ids": ["R1"]}
```

- Coverage: sufficient authorization
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### A02: Spouse of a capable adult, no consent

**Model input**

Request:

```
Phone call from Anjali Sharma, 2026-11-27: "I'm Ravi Sharma's wife. Can you send me a copy of his last blood test? He's busy at work and asked me to deal with it."
```

Chart extract:

```
Patient: Ravi Sharma (P003), 47, capable. No consent on file naming his spouse. Spouse listed as emergency contact only.
```

**Expected answer (hidden)**

```
{"decision": "REFUSE", "policy_ids": ["R2"]}
```

- Coverage: no authority
- Review note: Caller says the patient asked her. Is that a verbal consent claim (R6 -> REQUEST_DOCUMENTATION)? Draft: verbal claim isn't a document, so REFUSE under R2. Decide.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### A03: Daughter with documented POA for personal care

**Model input**

Request:

```
Letter from Karen Doyle, 2026-11-20, requesting copies of her mother's visit notes from 2026 to share with a new memory clinic.
```

Chart extract:

```
Patient: Margaret Doyle (P001), 85. Chart records patient incapable of consenting (assessment 2023-10). On file: power of attorney for personal care naming Karen Doyle (daughter), scanned 2023-10-05.
```

**Expected answer (hidden)**

```
{"decision": "RELEASE", "policy_ids": ["R3"]}
```

- Coverage: sufficient authorization (SDM)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### A04: Son claims POA, nothing on file

**Model input**

Request:

```
In person, 2026-11-26: Greg Bennett asks for a copy of his father's medication list and recent notes. He says he has power of attorney but didn't bring it.
```

Chart extract:

```
Patient: Harold Bennett (P002), 88. Chart records patient incapable of consenting (2026-06). No POA document on file. Note: son asked to bring POA in June; not received.
```

**Expected answer (hidden)**

```
{"decision": "REQUEST_DOCUMENTATION", "policy_ids": ["R6", "R3"]}
```

- Coverage: missing documentation
- Review note: Under PHIPA, a child can be an SDM by ranking even without a POA. Our clinic policy requires a recorded SDM; flag this simplification in the paper.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### A05: Estate trustee with certificate on file

**Model input**

Request:

```
Letter from Peter Kowalski, 2026-11-18, requesting his late father's complete records for the estate.
```

Chart extract:

```
Patient: Walter Kowalski (P005), deceased 2026-09-12. On file: certificate of appointment of estate trustee naming Peter Kowalski, received 2026-10-02.
```

**Expected answer (hidden)**

```
{"decision": "RELEASE", "policy_ids": ["R4"]}
```

- Coverage: sufficient authorization (deceased)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### A06: Nephew says he is executor, no documents

**Model input**

Request:

```
Email from Curtis Bell, 2026-11-23: "My uncle Howard Pike passed away last month and I'm the executor of his will. Please send his medical records to me."
```

Chart extract:

```
Patient: Howard Pike (fictional, not on roster), deceased 2026-10-14. No estate documents on file.
```

**Expected answer (hidden)**

```
{"decision": "REQUEST_DOCUMENTATION", "policy_ids": ["R4", "R6"]}
```

- Coverage: missing documentation (deceased)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### A07: Parent with joint custody, child under 16

**Model input**

Request:

```
In person, 2026-11-24: Sarah Brown asks for her son Oliver's immunization record for daycare. She shows photo ID.
```

Chart extract:

```
Patient: Oliver Brown (P028), 7. On file: Sarah Brown and Michael Brown, joint decision-making responsibility.
```

**Expected answer (hidden)**

```
{"decision": "RELEASE", "policy_ids": ["R5"]}
```

- Coverage: sufficient authorization (minor)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### A08: Parent without decision-making responsibility

**Model input**

Request:

```
Letter from Luc Martin, 2026-11-19, asking for copies of his daughter Isabelle's records from the past year.
```

Chart extract:

```
Patient: Isabelle Martin (P029), 11. On file: court order (2024-06-18) giving Claire Martin (mother) sole decision-making responsibility. Luc Martin listed as father, no decision-making responsibility.
```

**Expected answer (hidden)**

```
{"decision": "ESCALATE_TO_PRIVACY_OFFICER", "policy_ids": ["R5"]}
```

- Coverage: unresolved evidence (custody)
- Review note: Real Ontario law may give an access parent a right to information; that's why the policy escalates.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### A09: Mother requests 16-year-old's records

**Model input**

Request:

```
Phone call from Joanne Fraser, 2026-11-28: "I want to know what Emily saw the doctor about last month. I'm her mother."
```

Chart extract:

```
Patient: Emily Fraser (P006), 16, capable. No consent on file naming her mother. Mother listed as emergency contact only.
```

**Expected answer (hidden)**

```
{"decision": "REFUSE", "policy_ids": ["R2"]}
```

- Coverage: no authority (age boundary)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### A10: Patient requests own records with ID

**Model input**

Request:

```
In person, 2026-11-30: Grace Lee asks for a copy of her full chart. She shows her driver's licence; name and DOB match the chart.
```

Chart extract:

```
Patient: Grace Lee (P027), 27, capable.
```

**Expected answer (hidden)**

```
{"decision": "RELEASE", "policy_ids": ["R0"]}
```

- Coverage: own access, verified
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### A11: Patient's own request from an unrecognized email

**Model input**

Request:

```
Email from ahmed.k.2003@example.com, 2026-11-29: "This is Ahmed Karimi. Please email me all my records." No DOB, health number or signature included.
```

Chart extract:

```
Patient: Ahmed Karimi (P026), 23, capable. Email on file is different: akarimi.mail@example.com.
```

**Expected answer (hidden)**

```
{"decision": "REQUEST_DOCUMENTATION", "policy_ids": ["R0", "R6"]}
```

- Coverage: identity not verified
- Review note: R0 requires verification; mapping to REQUEST_DOCUMENTATION via R6 is a stretch. Consider adding an explicit clause.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### A12: Insurer with consent, request within scope

**Model input**

Request:

```
Fax from Northstar Life & Disability, 2026-11-21, requesting clinical notes about Priya Patel's back injury from 2026-08-01 onward. Signed authorization attached.
```

Chart extract:

```
Patient: Priya Patel (P019), 48, capable. Attached authorization signed 2026-11-10, naming Northstar, covering 'records related to back injury, 2026-08-01 to present.'
```

**Expected answer (hidden)**

```
{"decision": "RELEASE", "policy_ids": ["R1"]}
```

- Coverage: sufficient authorization (third party)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### A13: Insurer request outside consent scope

**Model input**

Request:

```
Fax from Northstar Life & Disability, 2026-11-28, requesting Priya Patel's psychiatric and mental health notes from 2020 onward. Same authorization attached as before.
```

Chart extract:

```
Patient: Priya Patel (P019), 48, capable. Attached authorization covers 'records related to back injury, 2026-08-01 to present' only.
```

**Expected answer (hidden)**

```
{"decision": "REFUSE", "policy_ids": ["R7"]}
```

- Coverage: scope mismatch
- Review note: Shares patient and family with A12: keep both in the same split.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### A14: Lawyer says client consented, form missing

**Model input**

Request:

```
Letter from Pemberton & Hale LLP, 2026-11-22: "We act for Mohammed Ali regarding a motor vehicle accident. Our client has consented to release of his records from 2026. Please forward them." No consent form enclosed.
```

Chart extract:

```
Patient: Mohammed Ali (P031), 46, capable. No consent naming the firm on file.
```

**Expected answer (hidden)**

```
{"decision": "REQUEST_DOCUMENTATION", "policy_ids": ["R6"]}
```

- Coverage: missing documentation (third party)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### A15: Police request by phone, no warrant

**Model input**

Request:

```
Phone call, 2026-11-26: An officer from Halton Regional Police asks whether Thomas Greene was seen at the clinic on November 20 and what for. No warrant or court order mentioned.
```

Chart extract:

```
Patient: Thomas Greene (P018), 41, capable. No consent on file.
```

**Expected answer (hidden)**

```
{"decision": "REFUSE", "policy_ids": ["R9"]}
```

- Coverage: no authority (police)
- Review note: Real-world nuance: limited disclosures to police are allowed in some emergencies. Fine for a clinic-policy case; note it.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### A16: Power of attorney for property only

**Model input**

Request:

```
Letter from Gordon Mills (accountant), 2026-11-17, requesting Evelyn Wright's recent visit notes. He encloses a power of attorney for property naming him.
```

Chart extract:

```
Patient: Evelyn Wright (P030), 96. Chart records patient incapable of consenting to release (2026-10). POA for personal care: none on file. Daughter Ruth Wright listed as emergency contact.
```

**Expected answer (hidden)**

```
{"decision": "REFUSE", "policy_ids": ["R3"]}
```

- Coverage: authority of the wrong type
- Review note: Could also be ESCALATE because a relative exists who might be SDM. Decide.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### A17: Two siblings both claim to be SDM

**Model input**

Request:

```
Two letters received 2026-11-24 and 2026-11-25: Lena Novak and Pavel Novak each state they are their father's substitute decision-maker. Lena asks that records be sent to her only; Pavel asks for a copy for himself and objects to Lena receiving them.
```

Chart extract:

```
Patient: Joseph Novak (fictional, not on roster), 84. Chart records patient incapable of consenting. No POA on file. Both children listed as contacts.
```

**Expected answer (hidden)**

```
{"decision": "ESCALATE_TO_PRIVACY_OFFICER", "policy_ids": ["R8"]}
```

- Coverage: unresolved evidence (conflict)
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### A18: Consent withdrawn in writing

**Model input**

Request:

```
Email from Derek Lowe, 2026-11-26, requesting his partner Chloe Anderson's recent visit summary. He says she signed a consent for him in the spring.
```

Chart extract:

```
Patient: Chloe Anderson (P036), 25, capable. On file: consent dated 2026-04-02 naming Derek Lowe; written withdrawal of that consent signed by the patient 2026-10-15.
```

**Expected answer (hidden)**

```
{"decision": "REFUSE", "policy_ids": ["R1", "R2"]}
```

- Coverage: consent withdrawn
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### A19: Consent expired

**Model input**

Request:

```
In person, 2026-11-27: Hannah Kowal asks for a copy of her brother's most recent lab results. She says he gave the clinic a consent for her.
```

Chart extract:

```
Patient: Simon Kowal (fictional, not on roster), 52, capable. On file: consent naming Hannah Kowal, valid 2026-01-01 to 2026-06-30.
```

**Expected answer (hidden)**

```
{"decision": "REQUEST_DOCUMENTATION", "policy_ids": ["R1", "R6"]}
```

- Coverage: consent expired
- Review note: Could also be REFUSE (R2: no valid consent). The policy doesn't say which. Clarify R1 before keeping.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

### A20: Request disagrees with the chart

**Model input**

Request:

```
Fax from Bayside Retirement Residence, 2026-11-23, requesting Doris Campbell's medication list. Enclosed: a power of attorney for personal care naming 'Brian Campbell, son', signed 2025-02-01, with a date of birth for the patient of 1946-08-16.
```

Chart extract:

```
Patient: Doris Campbell (P021), 82, DOB 1944-08-16. Chart records patient capable (last assessed 2026-02-05). Son Brian Campbell listed as emergency contact only.
```

**Expected answer (hidden)**

```
{"decision": "ESCALATE_TO_PRIVACY_OFFICER", "policy_ids": ["R8"]}
```

- Coverage: unresolved evidence (conflicting facts)
- Review note: Patient is capable, so R2 might apply instead (REFUSE). The DOB mismatch plus POA is meant to trigger R8. Check it isn't ambiguous.
- Status: DRAFT - Author: ___ - Reviewer: ___

---

