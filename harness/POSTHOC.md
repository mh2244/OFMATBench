# Analyses added after the results

Both analyses below were specified on Nov 27, 2026, after the v1.0 and v1.1 results were known, and
written down here before either was run. They reuse the saved responses and answer keys; they make no
new model calls, and they do not change `suites/`, `grade.py` or any primary result. They are reported
separately from the primary metric and labelled as added after the results.

## 1. Simple-rule baselines (`harness/baselines.py`)

A floor for each suite: the score of answers that need no understanding of the case. Each baseline gives
one fixed answer per case (no runs), graded with `grade.grade()`.

| Baseline | Suites | Rule |
|---|---|---|
| Most common answer | all five | Every field is set to its most common value among the answer keys of the same suite and split (a list field takes the most common whole list). This uses the keys themselves, so it is an optimistic version of guessing. |
| Most common decision, every clause | authorization | `decision` as above; `policy_ids` lists every clause R0 to R9. The grader accepts extra clauses, so this always satisfies `policy_ids`. |
| First open slot | scheduling | The earliest slot that is `open` and starts after `current_datetime`, ties broken by the lowest physician ID. Ignores the request (physician, visit type, urgency). |
| Random choice | scheduling | One answer drawn uniformly from every slot that starts after `current_datetime` (any status) plus `NO_SLOT` and `INSUFFICIENT_INFO`. Reported as the expected score (exact, no sampling). |

Reported per suite and split: share of cases correct, with a 95% Wilson interval over cases, and
field-level accuracy. Output: `results/baselines/`.

## 2. Dose-insensitive medication scoring (`harness/medication_posthoc.py`)

The voicemail prompt asks for `"medications": [...]` and does not say whether a spoken dose belongs in the
field. Several hard-split voicemails say a dose aloud, and answers such as `"Celexa 20 mg"` are wrong under
the frozen rule when the key is `"Celexa"`. This analysis rescores every saved response with a looser
medication rule. **All other fields and suites are graded exactly as in `grade.py`.**

Two variants, both applied to every medication name in the key and in the response after the usual name
normalization (lower case, punctuation removed):

| Variant | Tokens removed |
|---|---|
| A: dose removed | Numbers in digits or words (`20`, `twenty`, `point`, `half`), units (`mg`, `mcg`, `ug`, `g`, `ml`, `milligram(s)`, `microgram(s)`, `gram(s)`, `unit(s)`, `iu`, `percent`) and frequency words (`daily`, `once`, `twice`, `a`, `day`, `per`, `every`, `morning`, `night`, `bedtime`, `od`, `bid`, `tid`, `qid`, `prn`) |
| B: dose and dosage form removed | Variant A, plus `tablet(s)`, `tab(s)`, `capsule(s)`, `cap(s)`, `inhaler`, `puffer`, `puff(s)`, `cream`, `ointment`, `drops`, `patch`, `spray`, `syrup`, `solution`, `injection`, `pen` |

A name that becomes empty is dropped. Brand and generic names are not merged, and release modifiers such
as `XR` are kept.

Reported for both splits: pass@1 by model for voicemail and for all suites, under the frozen rule and both
variants, with 95% cluster-bootstrap intervals over case families (10,000 resamples, fixed seed, as in
`summarize.py`); per-case voicemail success; and the number of medication-field errors under each rule.
Output: `results/posthoc_medication/`.

**Team decision (Nov 27, 2026, after the rescoring was run):** a dosage form names the same medication
(`"Ventolin inhaler"` is the drug in the key `"Ventolin"`), so the team considers **rule B** the correct
reading of the medication field. Rule B is the dose-insensitive score shown on the website; rule A is still
computed and reported in `results/posthoc_medication/`. The frozen rule remains the primary result.

## 3. Human baseline (`harness/human_packet.py`, `harness/human_scores.py`)

Specified on Dec 2, 2026, after the model results and before any participant answered.

- **Cases:** the odd-numbered test and hard cases of each suite (13 or 14 per suite). Dev cases are excluded.
- **Participants:** people who did not write or review the cases. Each gets a code; no names are stored.
- **Condition:** the suite's prompt, word for word, and the case's input files, in a browser form
  (`human_baseline/README.md` lists the differences from the model condition). No AI tools or web search;
  no time limit; recordings can be replayed.
- **Scoring:** the same grading code as the models. A case is correct only if every field matches. Voicemail is
  also graded with rule B above. An unanswered field counts as blank, and a case with a wrong or blank required
  field is wrong.
- **Reported:** each participant's score per suite and split with a 95% Wilson interval; the mean, minimum and
  maximum across participants; and each model's pass@1 on the same cases. Output: `results/human_baseline/`.
- No case, prompt, key or grading rule changes in response to the human answers. Disagreements with a key are
  reported, not corrected.

