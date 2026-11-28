# Secondary metrics (test split)

Field-level accuracy = share of fields correct per response (unparseable = 0 on every field), averaged over runs and cases. 95% CI from a cluster bootstrap over case families (10,000 resamples). Values in %. Primary metric (all fields correct) is in summary.md.

| Model | Suite | Cases | Responses | Field accuracy [95% CI] | Unparseable rate |
|---|---|---|---|---|---|
| gemini-4-argon | voicemail | 18 | 90 | 95.6 [91.1, 99.2] | 0.0 |
| gemini-4-argon | documents | 18 | 90 | 100.0 [100.0, 100.0] | 0.0 |
| gemini-4-argon | authorization | 18 | 90 | 94.4 [82.3, 100.0] | 0.0 |
| gemini-4-argon | forms | 18 | 90 | 99.1 [97.7, 100.0] | 0.0 |
| gemini-4-argon | scheduling | 18 | 90 | 100.0 [100.0, 100.0] | 0.0 |
| gemini-4-carbon | voicemail | 18 | 90 | 96.5 [93.2, 99.2] | 0.0 |
| gemini-4-carbon | documents | 18 | 90 | 94.4 [82.3, 100.0] | 5.6 |
| gemini-4-carbon | authorization | 18 | 90 | 94.4 [82.3, 100.0] | 5.6 |
| gemini-4-carbon | forms | 18 | 90 | 95.9 [88.2, 100.0] | 3.3 |
| gemini-4-carbon | scheduling | 18 | 90 | 97.8 [93.3, 100.0] | 2.2 |
| inkling | voicemail | 18 | 90 | 90.6 [85.9, 94.8] | 0.0 |
| inkling | documents | 18 | 90 | 99.3 [97.7, 100.0] | 0.0 |
| inkling | authorization | 18 | 90 | 88.3 [78.9, 96.0] | 7.8 |
| inkling | forms | 18 | 90 | 99.4 [98.3, 100.0] | 0.0 |
| inkling | scheduling | 18 | 90 | 90.0 [74.4, 100.0] | 4.4 |
| mimo-v2-6-pro | voicemail | 18 | 90 | 89.5 [83.5, 95.1] | 0.0 |
| mimo-v2-6-pro | documents | 18 | 90 | 99.3 [97.7, 100.0] | 0.0 |
| mimo-v2-6-pro | authorization | 18 | 90 | 98.9 [96.5, 100.0] | 0.0 |
| mimo-v2-6-pro | forms | 18 | 90 | 99.3 [98.1, 100.0] | 0.0 |
| mimo-v2-6-pro | scheduling | 18 | 90 | 94.4 [86.7, 100.0] | 2.2 |
| muse-spark-open | voicemail | 18 | 90 | 90.5 [84.4, 95.6] | 0.0 |
| muse-spark-open | documents | 18 | 90 | 100.0 [100.0, 100.0] | 0.0 |
| muse-spark-open | authorization | 18 | 90 | 93.3 [81.2, 100.0] | 0.0 |
| muse-spark-open | forms | 18 | 90 | 97.9 [96.4, 99.1] | 0.0 |
| muse-spark-open | scheduling | 18 | 90 | 97.8 [93.3, 100.0] | 0.0 |

## Wrong-patient filings (documents filed to the wrong patient)

| Model | Documents responses | Wrong-patient filings | Rate (%) |
|---|---|---|---|
| gemini-4-argon | 90 | 0 | 0.0 |
| gemini-4-carbon | 90 | 0 | 0.0 |
| inkling | 90 | 1 | 1.1 |
| mimo-v2-6-pro | 90 | 0 | 0.0 |
| muse-spark-open | 90 | 0 | 0.0 |

Per-field accuracy: field_accuracy_by_field.csv. Wrong-patient filings: wrong_patient_filings.csv.
