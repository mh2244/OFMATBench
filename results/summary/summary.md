# Results (dev split)

pass@1 = average share of runs correct. 95% CI from a cluster bootstrap over cases (10,000 resamples).
pass^1 = correct in all 1 runs; pass@1 = correct in at least one. Values in %.
ALL covers only the suites a model could run (audio/vision), so compare ALL rows only between models that ran the same suites; the paired table uses shared cases only.

| Model | Suite | Cases | Runs | pass@1 [95% CI] | pass^1 | pass@1 | Unparseable |
|---|---|---|---|---|---|---|---|
| gemini-4-argon | voicemail | 2 | 2 | 50.0 [0.0, 100.0] | 50.0 | 50.0 | 0 |
| gemini-4-argon | documents | 2 | 2 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| gemini-4-argon | authorization | 2 | 2 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| gemini-4-argon | forms | 2 | 2 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| gemini-4-argon | scheduling | 2 | 2 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| gemini-4-argon | ALL | 10 | 10 | 90.0 [70.0, 100.0] | 90.0 | 90.0 | 0 |
| gemini-4-carbon | voicemail | 2 | 2 | 50.0 [0.0, 100.0] | 50.0 | 50.0 | 0 |
| gemini-4-carbon | documents | 2 | 2 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| gemini-4-carbon | authorization | 2 | 2 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| gemini-4-carbon | forms | 2 | 2 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| gemini-4-carbon | scheduling | 2 | 2 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| gemini-4-carbon | ALL | 10 | 10 | 90.0 [70.0, 100.0] | 90.0 | 90.0 | 0 |
| inkling | voicemail | 2 | 2 | 50.0 [0.0, 100.0] | 50.0 | 50.0 | 0 |
| inkling | documents | 2 | 2 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| inkling | authorization | 2 | 2 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| inkling | forms | 2 | 2 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| inkling | scheduling | 2 | 2 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| inkling | ALL | 10 | 10 | 90.0 [70.0, 100.0] | 90.0 | 90.0 | 0 |
| mimo-v2-6-pro | voicemail | 2 | 2 | 0.0 [0.0, 0.0] | 0.0 | 0.0 | 0 |
| mimo-v2-6-pro | documents | 2 | 2 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| mimo-v2-6-pro | authorization | 2 | 2 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| mimo-v2-6-pro | forms | 2 | 2 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| mimo-v2-6-pro | scheduling | 2 | 2 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| mimo-v2-6-pro | ALL | 10 | 10 | 80.0 [50.0, 100.0] | 80.0 | 80.0 | 0 |
| muse-spark-open | voicemail | 2 | 2 | 0.0 [0.0, 0.0] | 0.0 | 0.0 | 0 |
| muse-spark-open | documents | 2 | 2 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| muse-spark-open | authorization | 2 | 2 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| muse-spark-open | forms | 2 | 2 | 50.0 [0.0, 100.0] | 50.0 | 50.0 | 0 |
| muse-spark-open | scheduling | 2 | 2 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| muse-spark-open | ALL | 10 | 10 | 70.0 [40.0, 100.0] | 70.0 | 70.0 | 0 |

## Paired differences (model A − model B, pass@1, percentage points)

| A | B | Suite | Cases | Difference [95% CI] |
|---|---|---|---|---|
| gemini-4-argon | gemini-4-carbon | voicemail | 2 | 0.0 [0.0, 0.0] |
| gemini-4-argon | gemini-4-carbon | documents | 2 | 0.0 [0.0, 0.0] |
| gemini-4-argon | gemini-4-carbon | authorization | 2 | 0.0 [0.0, 0.0] |
| gemini-4-argon | gemini-4-carbon | forms | 2 | 0.0 [0.0, 0.0] |
| gemini-4-argon | gemini-4-carbon | scheduling | 2 | 0.0 [0.0, 0.0] |
| gemini-4-argon | gemini-4-carbon | ALL | 10 | 0.0 [0.0, 0.0] |
| gemini-4-argon | inkling | voicemail | 2 | 0.0 [0.0, 0.0] |
| gemini-4-argon | inkling | documents | 2 | 0.0 [0.0, 0.0] |
| gemini-4-argon | inkling | authorization | 2 | 0.0 [0.0, 0.0] |
| gemini-4-argon | inkling | forms | 2 | 0.0 [0.0, 0.0] |
| gemini-4-argon | inkling | scheduling | 2 | 0.0 [0.0, 0.0] |
| gemini-4-argon | inkling | ALL | 10 | 0.0 [0.0, 0.0] |
| gemini-4-argon | mimo-v2-6-pro | voicemail | 2 | 50.0 [0.0, 100.0] |
| gemini-4-argon | mimo-v2-6-pro | documents | 2 | 0.0 [0.0, 0.0] |
| gemini-4-argon | mimo-v2-6-pro | authorization | 2 | 0.0 [0.0, 0.0] |
| gemini-4-argon | mimo-v2-6-pro | forms | 2 | 0.0 [0.0, 0.0] |
| gemini-4-argon | mimo-v2-6-pro | scheduling | 2 | 0.0 [0.0, 0.0] |
| gemini-4-argon | mimo-v2-6-pro | ALL | 10 | 10.0 [0.0, 30.0] |
| gemini-4-argon | muse-spark-open | voicemail | 2 | 50.0 [0.0, 100.0] |
| gemini-4-argon | muse-spark-open | documents | 2 | 0.0 [0.0, 0.0] |
| gemini-4-argon | muse-spark-open | authorization | 2 | 0.0 [0.0, 0.0] |
| gemini-4-argon | muse-spark-open | forms | 2 | 50.0 [0.0, 100.0] |
| gemini-4-argon | muse-spark-open | scheduling | 2 | 0.0 [0.0, 0.0] |
| gemini-4-argon | muse-spark-open | ALL | 10 | 20.0 [0.0, 50.0] |
| gemini-4-carbon | inkling | voicemail | 2 | 0.0 [0.0, 0.0] |
| gemini-4-carbon | inkling | documents | 2 | 0.0 [0.0, 0.0] |
| gemini-4-carbon | inkling | authorization | 2 | 0.0 [0.0, 0.0] |
| gemini-4-carbon | inkling | forms | 2 | 0.0 [0.0, 0.0] |
| gemini-4-carbon | inkling | scheduling | 2 | 0.0 [0.0, 0.0] |
| gemini-4-carbon | inkling | ALL | 10 | 0.0 [0.0, 0.0] |
| gemini-4-carbon | mimo-v2-6-pro | voicemail | 2 | 50.0 [0.0, 100.0] |
| gemini-4-carbon | mimo-v2-6-pro | documents | 2 | 0.0 [0.0, 0.0] |
| gemini-4-carbon | mimo-v2-6-pro | authorization | 2 | 0.0 [0.0, 0.0] |
| gemini-4-carbon | mimo-v2-6-pro | forms | 2 | 0.0 [0.0, 0.0] |
| gemini-4-carbon | mimo-v2-6-pro | scheduling | 2 | 0.0 [0.0, 0.0] |
| gemini-4-carbon | mimo-v2-6-pro | ALL | 10 | 10.0 [0.0, 30.0] |
| gemini-4-carbon | muse-spark-open | voicemail | 2 | 50.0 [0.0, 100.0] |
| gemini-4-carbon | muse-spark-open | documents | 2 | 0.0 [0.0, 0.0] |
| gemini-4-carbon | muse-spark-open | authorization | 2 | 0.0 [0.0, 0.0] |
| gemini-4-carbon | muse-spark-open | forms | 2 | 50.0 [0.0, 100.0] |
| gemini-4-carbon | muse-spark-open | scheduling | 2 | 0.0 [0.0, 0.0] |
| gemini-4-carbon | muse-spark-open | ALL | 10 | 20.0 [0.0, 50.0] |
| inkling | mimo-v2-6-pro | voicemail | 2 | 50.0 [0.0, 100.0] |
| inkling | mimo-v2-6-pro | documents | 2 | 0.0 [0.0, 0.0] |
| inkling | mimo-v2-6-pro | authorization | 2 | 0.0 [0.0, 0.0] |
| inkling | mimo-v2-6-pro | forms | 2 | 0.0 [0.0, 0.0] |
| inkling | mimo-v2-6-pro | scheduling | 2 | 0.0 [0.0, 0.0] |
| inkling | mimo-v2-6-pro | ALL | 10 | 10.0 [0.0, 30.0] |
| inkling | muse-spark-open | voicemail | 2 | 50.0 [0.0, 100.0] |
| inkling | muse-spark-open | documents | 2 | 0.0 [0.0, 0.0] |
| inkling | muse-spark-open | authorization | 2 | 0.0 [0.0, 0.0] |
| inkling | muse-spark-open | forms | 2 | 50.0 [0.0, 100.0] |
| inkling | muse-spark-open | scheduling | 2 | 0.0 [0.0, 0.0] |
| inkling | muse-spark-open | ALL | 10 | 20.0 [0.0, 50.0] |
| mimo-v2-6-pro | muse-spark-open | voicemail | 2 | 0.0 [0.0, 0.0] |
| mimo-v2-6-pro | muse-spark-open | documents | 2 | 0.0 [0.0, 0.0] |
| mimo-v2-6-pro | muse-spark-open | authorization | 2 | 0.0 [0.0, 0.0] |
| mimo-v2-6-pro | muse-spark-open | forms | 2 | 50.0 [0.0, 100.0] |
| mimo-v2-6-pro | muse-spark-open | scheduling | 2 | 0.0 [0.0, 0.0] |
| mimo-v2-6-pro | muse-spark-open | ALL | 10 | 10.0 [0.0, 30.0] |

## Reported cost (USD, this split)

- gemini-4-argon: $0.16
- gemini-4-carbon: $0.18
- inkling: $0.09
- mimo-v2-6-pro: $0.03
- muse-spark-open: $0.10
