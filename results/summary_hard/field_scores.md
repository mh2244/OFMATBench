# Secondary metrics (hard split)

Field-level accuracy = share of fields correct per response (unparseable = 0 on every field), averaged over runs and cases. 95% CI from a cluster bootstrap over case families (10,000 resamples). Values in %. Primary metric (all fields correct) is in summary.md.

| Model | Suite | Cases | Responses | Field accuracy [95% CI] | Unparseable rate |
|---|---|---|---|---|---|
| gemini-4-argon | voicemail | 10 | 50 | 90.6 [84.0, 96.6] | 0.0 |
| gemini-4-argon | documents | 10 | 50 | 93.3 [80.0, 100.0] | 0.0 |
| gemini-4-argon | authorization | 10 | 50 | 100.0 [100.0, 100.0] | 0.0 |
| gemini-4-argon | forms | 10 | 50 | 100.0 [100.0, 100.0] | 0.0 |
| gemini-4-argon | scheduling | 10 | 50 | 90.0 [70.0, 100.0] | 0.0 |
| gemini-4-carbon | voicemail | 10 | 50 | 93.4 [88.6, 98.0] | 0.0 |
| gemini-4-carbon | documents | 10 | 50 | 90.0 [73.3, 100.0] | 2.0 |
| gemini-4-carbon | authorization | 10 | 50 | 100.0 [100.0, 100.0] | 0.0 |
| gemini-4-carbon | forms | 10 | 50 | 100.0 [100.0, 100.0] | 0.0 |
| gemini-4-carbon | scheduling | 10 | 50 | 90.0 [70.0, 100.0] | 2.0 |
| inkling | voicemail | 10 | 50 | 74.9 [65.1, 84.6] | 6.0 |
| inkling | documents | 10 | 50 | 96.0 [88.0, 100.0] | 0.0 |
| inkling | authorization | 10 | 50 | 51.0 [29.0, 74.0] | 46.0 |
| inkling | forms | 10 | 50 | 100.0 [100.0, 100.0] | 0.0 |
| inkling | scheduling | 10 | 50 | 80.0 [56.0, 100.0] | 0.0 |
| mimo-v2-6-pro | voicemail | 10 | 50 | 84.6 [75.7, 92.9] | 0.0 |
| mimo-v2-6-pro | documents | 10 | 50 | 92.0 [80.7, 100.0] | 2.0 |
| mimo-v2-6-pro | authorization | 10 | 50 | 91.0 [81.0, 100.0] | 2.0 |
| mimo-v2-6-pro | forms | 10 | 50 | 100.0 [100.0, 100.0] | 0.0 |
| mimo-v2-6-pro | scheduling | 10 | 50 | 94.0 [86.0, 100.0] | 0.0 |
| muse-spark-open | voicemail | 10 | 50 | 87.7 [81.4, 93.4] | 0.0 |
| muse-spark-open | documents | 10 | 50 | 94.7 [86.7, 100.0] | 0.0 |
| muse-spark-open | authorization | 10 | 50 | 91.0 [78.0, 100.0] | 0.0 |
| muse-spark-open | forms | 10 | 50 | 99.8 [99.4, 100.0] | 0.0 |
| muse-spark-open | scheduling | 10 | 50 | 94.0 [82.0, 100.0] | 0.0 |

## Wrong-patient filings (documents filed to the wrong patient)

| Model | Documents responses | Wrong-patient filings | Rate (%) |
|---|---|---|---|
| gemini-4-argon | 50 | 0 | 0.0 |
| gemini-4-carbon | 50 | 0 | 0.0 |
| inkling | 50 | 3 | 6.0 |
| mimo-v2-6-pro | 50 | 4 | 8.0 |
| muse-spark-open | 50 | 0 | 0.0 |

Per-field accuracy: field_accuracy_by_field.csv. Wrong-patient filings: wrong_patient_filings.csv.
