s# OFMATBench Ten Day Delivery Plan Draft

Updated November 20, 2026. The project has ten days. Retain five suites: voicemail understanding, document routing, records access authorization, form completion, and appointment scheduling. Audio is a priority. This plan replaces the previous six-week proposal. Dataset sizes, model counts, and assignments below are proposed defaults, not locked decisions.

The deliverable is a small, reproducible benchmark pilot with reviewed cases, an automated runner and grader, an audio comparison experiment, and a concise report. Results will describe the sampled cases rather than establish a definitive model ranking or deployment readiness. All repository additions and edits use English.

**Keep the scope small.** Use model API calls with tools disabled. Exclude a website, live voice conversations, speech generation, RAG, fine-tuning, agent environments, and a separate improvement-method study from this deadline. Appointment scheduling selects a slot from static JSON; it does not execute a booking. Cases use fictional patients.

| Suite | Existing directories | Minimum task | Output and grading |
|---|---|---|---|
| Voicemail understanding | 01, 02 | Identify intent, explicit request details, and priority under a supplied protocol | Separate intents from urgency; score labels, required fields, and full-task success |
| Document routing | 04, 05 | Identify document type and patient, or flag an unresolved identity | patient_id, document_type, flags; report incorrect patient assignments separately |
| Records access authorization | 03 | Apply a short, fixed policy excerpt to a fictional request | decision and supporting policy_ids; distinguish refusal from missing documentation |
| Form completion | 06 | Fill a short form from explicit chart facts | Field values or MISSING/CONFLICT; report unsupported values separately |
| Appointment scheduling | 11 | Select the earliest slot satisfying explicit rules | slot_id or a defined no-slot/insufficient-information result; validate all constraints |

Exclude the previous standalone billing, refill review, health-card, and relationship-termination suites. A refill-related voicemail only tests intent recognition. Existing directories and suite_specs.md are earlier drafts; map them to the five logical suites and revise specifications on Day 1. Directory renaming is optional. Notify the group when shared prompts or labels change, as required by the README.

**Dataset target: 50 base cases, not 150.** Allocate two development cases and eight held-out test cases per suite: 10 development cases and 40 test cases overall. Use development cases for prompt changes and debugging. Never include their scores in the final test results. Keep patients and case families separate across splits, including across suites. All representations of one case remain in the same split.

Each suite's eight test cases should cover a few routine cases and several distinct boundary conditions. Choose cases for rule and failure-mode coverage rather than trying to fill every label equally. Record the coverage in a small table. Audio and document variants share a base case and do not count as additional independent cases.

| Suite | Essential coverage | Production shortcut |
|---|---|---|
| Voicemail | Clear requests, self-correction, multiple intents, missing details, protocol-defined escalation where review is available | Record 10 short messages, approximately 20–45 seconds each; manually transcribe what was actually said |
| Documents | Clear match, same name with different identifiers, identity conflict, missing identity, no matching patient | Use one or two simple document templates; create checked text and one scan per case |
| Authorization | Sufficient authorization, scope mismatch, missing documentation, unresolved evidence | Use one short, versioned set of policy excerpts with clause IDs |
| Forms | Complete fields, missing facts, conflicting facts | Use a short form with roughly 4–6 objective fields and compact chart summaries |
| Scheduling | Provider, duration and availability constraints, no slot, insufficient details | Use a small schedule with explicit date, timezone, and tie-breaking rules |

Do not build accent, multilingual, or systematic noise benchmarks within these ten days. Include natural pauses and self-corrections in the basic recordings. Additional noise or scan degradation is a stretch task only after the core deliverables are complete.

**Preserve answer quality while reducing volume.** Every case needs an author and another reviewer. Resolve disagreements before inclusion; revise or replace ambiguous cases. Clinical urgency labels require a supplied protocol and relevant expertise. If that review is unavailable by Day 2, retain audio but restrict it to administrative intents and explicit request details. Authorization cases likewise require source-based review; unresolved legal interpretations should not become answer keys. Models under evaluation must not generate or verify answers.

Keep model inputs, hidden answers, and review notes separate. A minimal case manifest records case_id, family_id, patient_group, split, suite, condition, input paths, and answer path. The runner sends only allowlisted input files, never answer sheets, Admin notes, or whole patient workbooks. Check rendered inputs for badges or annotations that reveal answers.

**Use two common models and one transcription backend as the default.** Choose two models with text and image support after confirming access on Day 1. Add one native-audio condition, reusing a provider if possible. Do not spend days integrating more providers. Model IDs, supported inputs, prices, and the pilot budget must be checked before paid runs.

| Experiment | Required comparison | Interpretation |
|---|---|---|
| Audio, primary | Accurate human transcript → LLM; automatic transcript → the same LLM; raw audio → one native-audio model | The first pair isolates transcription effects for a fixed downstream model. Native audio is a system-level comparison |
| Documents, secondary | Checked text versus one scan of the same facts | Use the same vision-capable models and the same answers |
| Other suites | Identical text inputs for the two common models | Compare application of supplied evidence and rules |

Generate and cache automatic transcripts once, then record the transcription backend, cost, and latency. If repeating downstream runs, explicitly state that the transcripts were fixed. Report transcription cost and latency separately and include them in any full-pipeline estimates. Do not present cached inference latency as online pipeline latency. Unsupported conditions are marked not applicable.

One formal run per configuration is the minimum. If the core runs finish on Day 7, repeat the audio conditions once on Day 8 as an exploratory consistency check. Do not promise a full repeated-run study or headline pass@k/pass^k estimates with this dataset. Build the exact run manifest and estimate its cost from a small development pilot before launching formal runs.

**Build only the essential evaluation code.** A runner, grader, and summary script are enough. Save raw responses and CSV/JSON results; no dashboard or general-purpose framework is required. Record model IDs, parameters, prompt/data versions, conditions, usage, latency, failures, and retries. Fix retry rules in advance. Treat malformed model answers as grading failures by default, and report infrastructure failures separately without silently dropping them.

Use deterministic grading for labels, normalized fields, sets, and schedule constraints. Define accepted formats and missing/conflict values before testing. Check the grader on malformed JSON, unsupported field values, incorrect patient matches, invalid slots, and valid-but-not-earliest slots. A small enumeration program is the scheduling baseline and answer checker; manually verify its boundary cases. Retain evidence in answer keys even when detailed evidence scoring is deferred.

**Daily schedule and completion gates.** Case authoring and engineering must proceed concurrently, with responsibilities assigned on Day 1.

| Day | Work | Required output |
|---|---|---|
| 1 | Confirm five specifications, assign owners/reviewers, choose models, verify API access and budget | A short input/output/grading specification for every suite and a successful development API call |
| 2 | Finish two development cases per suite; implement a runner and basic grader; confirm review capacity | All five suites have a development case that can run and be scored |
| 3 | Author held-out cases, record messages, generate documents; add transcription and audio adapters | Core runner works; test inputs are being produced without tuning against their outputs |
| 4 | Finish the target 40 test cases; independently review labels; inspect input payloads | Reviewed test data and accurate audio transcripts; remove or replace ambiguous cases |
| 5 | Fix issues using development data only; verify grader edge cases; measure costs | Working evaluation pipeline and a budgeted run manifest |
| 6 | Finish review and freeze cases, answers, prompts, configurations, and grader | A versioned test snapshot; no new features after this point |
| 7 | Run the core test matrix and resolve logged infrastructure failures | Complete raw outputs and first score tables |
| 8 | Analyze errors; optionally repeat audio runs; rerun affected systems if a documented benchmark bug is fixed | Verified tables, error categories, and a few illustrative cases |
| 9 | Write the report, create figures, and document reproduction | A complete draft with methods, results, limitations, and contributions |
| 10 | Audit numbers, check reproduction on development examples, rehearse presentation, package deliverables | Final report/slides, runnable code, reviewed data, and saved results |

If a frozen answer or grader is wrong, version the correction and regrade or rerun every affected system. Do not adjust prompts in response to test performance. Day 10 is a delivery buffer, not an extra feature-development day.

**Cut in this order if time slips.** First remove extra noise variants, degraded scans, additional providers, and repeated trials. Next remove the document text-versus-scan comparison while retaining document routing on one input format. If case review remains behind, reduce every suite to six reviewed test cases and report the actual denominators. Keep all five suites, the core audio comparison, independent answer review, and raw result logging. Do not substitute unreviewed labels to meet a case quota.

Native-audio access is a Day 2 dependency: if unavailable, retain accurate-transcript versus automatic-transcript evaluation and clearly report that the native-audio comparison could not be completed. This still measures audio-pipeline errors, but it must not be described as a native-audio evaluation.

**Report a few interpretable results.** Include per-suite success counts and denominators, key field scores, predefined critical-error counts, observed latency, and cost. Prioritize the paired change from accurate to automatic transcripts and a compact error analysis covering transcription, patient matching, rule application, unsupported values, and formatting. Use shared cases for comparisons. With eight test cases per suite, one case changes success by 12.5 percentage points; avoid definitive ranking claims. If uncertainty intervals are included, respect case-family or patient clustering and do not treat variants or repeats as independent observations.

Produce three core figures or tables: per-suite model results, the audio comparison, and a cost/latency summary. Include several reviewed failure examples. An improvement method, a website, and a larger benchmark are follow-up work rather than deadline commitments.

**Assign parallel responsibilities without assuming a team size.** The engineering owner builds execution and grading; the audio owner manages recording, transcripts, and audio conditions; the remaining suite owners prepare documents, policy cases, forms, and schedules. Reviewers cross-check cases written by someone else. People may combine roles. A strong individual contribution is the runner/grader plus the audio comparison, with teammates sharing case creation and review.

The next meeting should settle owners, reviewers, the Day 2 deliverables, and the API budget. A working ten-case development pipeline is the first milestone.
