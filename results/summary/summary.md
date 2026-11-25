# Results (test split)

pass@1 = average share of runs correct. 95% CI from a cluster bootstrap over cases (10,000 resamples).
pass^5 = correct in all 5 runs; pass@5 = correct in at least one. Values in %.
ALL covers only the suites a model could run (audio/vision), so compare ALL rows only between models that ran the same suites; the paired table uses shared cases only.

| Model | Suite | Cases | Runs | pass@1 [95% CI] | pass^5 | pass@5 | Unparseable |
|---|---|---|---|---|---|---|---|
| gemini-4-argon | voicemail | 18 | 90 | 77.8 [55.6, 94.4] | 77.8 | 77.8 | 0 |
| gemini-4-argon | documents | 18 | 90 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| gemini-4-argon | authorization | 18 | 90 | 94.4 [82.4, 100.0] | 94.4 | 94.4 | 0 |
| gemini-4-argon | forms | 18 | 90 | 91.1 [77.8, 100.0] | 88.9 | 94.4 | 0 |
| gemini-4-argon | scheduling | 18 | 90 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| gemini-4-argon | ALL | 90 | 450 | 92.7 [87.1, 97.5] | 92.2 | 93.3 | 0 |
| gemini-4-carbon | voicemail | 18 | 90 | 80.0 [61.1, 96.7] | 77.8 | 83.3 | 0 |
| gemini-4-carbon | documents | 18 | 90 | 94.4 [82.4, 100.0] | 94.4 | 94.4 | 5 |
| gemini-4-carbon | authorization | 18 | 90 | 94.4 [82.4, 100.0] | 94.4 | 94.4 | 5 |
| gemini-4-carbon | forms | 18 | 90 | 88.9 [72.2, 100.0] | 88.9 | 88.9 | 3 |
| gemini-4-carbon | scheduling | 18 | 90 | 97.8 [93.3, 100.0] | 94.4 | 100.0 | 2 |
| gemini-4-carbon | ALL | 90 | 450 | 91.1 [85.1, 96.3] | 90.0 | 92.2 | 15 |
| inkling | voicemail | 18 | 90 | 55.6 [35.6, 74.4] | 33.3 | 72.2 | 0 |
| inkling | documents | 18 | 90 | 98.9 [96.5, 100.0] | 94.4 | 100.0 | 0 |
| inkling | authorization | 18 | 90 | 85.6 [71.8, 95.8] | 66.7 | 94.4 | 7 |
| inkling | forms | 18 | 90 | 94.4 [83.3, 100.0] | 94.4 | 94.4 | 0 |
| inkling | scheduling | 18 | 90 | 90.0 [74.4, 100.0] | 88.9 | 94.4 | 4 |
| inkling | ALL | 90 | 450 | 84.9 [78.0, 91.1] | 75.6 | 91.1 | 11 |
| mimo-v2-6-pro | voicemail | 18 | 90 | 57.8 [38.9, 75.6] | 27.8 | 72.2 | 0 |
| mimo-v2-6-pro | documents | 18 | 90 | 98.9 [96.5, 100.0] | 94.4 | 100.0 | 0 |
| mimo-v2-6-pro | authorization | 18 | 90 | 98.9 [96.5, 100.0] | 94.4 | 100.0 | 0 |
| mimo-v2-6-pro | forms | 18 | 90 | 93.3 [81.1, 100.0] | 88.9 | 94.4 | 0 |
| mimo-v2-6-pro | scheduling | 18 | 90 | 94.4 [86.7, 100.0] | 83.3 | 100.0 | 2 |
| mimo-v2-6-pro | ALL | 90 | 450 | 88.7 [82.9, 93.8] | 77.8 | 93.3 | 2 |
| muse-spark-open | voicemail | 18 | 90 | 61.1 [42.2, 78.9] | 38.9 | 77.8 | 0 |
| muse-spark-open | documents | 18 | 90 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| muse-spark-open | authorization | 18 | 90 | 92.2 [80.0, 100.0] | 83.3 | 94.4 | 0 |
| muse-spark-open | forms | 18 | 90 | 78.9 [64.4, 91.1] | 55.6 | 94.4 | 0 |
| muse-spark-open | scheduling | 18 | 90 | 97.8 [93.3, 100.0] | 94.4 | 100.0 | 0 |
| muse-spark-open | ALL | 90 | 450 | 86.0 [79.8, 91.6] | 74.4 | 93.3 | 0 |

## Paired differences (model A − model B, pass@1, percentage points)

| A | B | Suite | Cases | Difference [95% CI] |
|---|---|---|---|---|
| gemini-4-argon | gemini-4-carbon | voicemail | 18 | -2.2 [-6.7, 0.0] |
| gemini-4-argon | gemini-4-carbon | documents | 18 | 5.6 [0.0, 17.6] |
| gemini-4-argon | gemini-4-carbon | authorization | 18 | 0.0 [0.0, 0.0] |
| gemini-4-argon | gemini-4-carbon | forms | 18 | 2.2 [0.0, 6.7] |
| gemini-4-argon | gemini-4-carbon | scheduling | 18 | 2.2 [0.0, 6.7] |
| gemini-4-argon | gemini-4-carbon | ALL | 90 | 1.6 [-0.5, 4.5] |
| gemini-4-argon | inkling | voicemail | 18 | 22.2 [4.4, 41.1] |
| gemini-4-argon | inkling | documents | 18 | 1.1 [0.0, 3.5] |
| gemini-4-argon | inkling | authorization | 18 | 8.9 [-8.9, 25.9] |
| gemini-4-argon | inkling | forms | 18 | -3.3 [-10.0, 0.0] |
| gemini-4-argon | inkling | scheduling | 18 | 10.0 [0.0, 24.4] |
| gemini-4-argon | inkling | ALL | 90 | 7.8 [1.8, 14.1] |
| gemini-4-argon | mimo-v2-6-pro | voicemail | 18 | 20.0 [6.7, 35.6] |
| gemini-4-argon | mimo-v2-6-pro | documents | 18 | 1.1 [0.0, 3.5] |
| gemini-4-argon | mimo-v2-6-pro | authorization | 18 | -4.4 [-16.7, 3.2] |
| gemini-4-argon | mimo-v2-6-pro | forms | 18 | -2.2 [-10.0, 3.3] |
| gemini-4-argon | mimo-v2-6-pro | scheduling | 18 | 5.6 [0.0, 13.3] |
| gemini-4-argon | mimo-v2-6-pro | ALL | 90 | 4.0 [-0.4, 8.5] |
| gemini-4-argon | muse-spark-open | voicemail | 18 | 16.7 [-2.2, 36.7] |
| gemini-4-argon | muse-spark-open | documents | 18 | 0.0 [0.0, 0.0] |
| gemini-4-argon | muse-spark-open | authorization | 18 | 2.2 [0.0, 5.6] |
| gemini-4-argon | muse-spark-open | forms | 18 | 12.2 [3.3, 23.3] |
| gemini-4-argon | muse-spark-open | scheduling | 18 | 2.2 [0.0, 6.7] |
| gemini-4-argon | muse-spark-open | ALL | 90 | 6.7 [2.0, 11.6] |
| gemini-4-carbon | inkling | voicemail | 18 | 24.4 [8.9, 42.2] |
| gemini-4-carbon | inkling | documents | 18 | -4.4 [-16.7, 3.3] |
| gemini-4-carbon | inkling | authorization | 18 | 8.9 [-8.2, 25.9] |
| gemini-4-carbon | inkling | forms | 18 | -5.6 [-16.7, 0.0] |
| gemini-4-carbon | inkling | scheduling | 18 | 7.8 [-4.4, 23.3] |
| gemini-4-carbon | inkling | ALL | 90 | 6.2 [-0.7, 13.0] |
| gemini-4-carbon | mimo-v2-6-pro | voicemail | 18 | 22.2 [8.9, 37.8] |
| gemini-4-carbon | mimo-v2-6-pro | documents | 18 | -4.4 [-16.7, 3.3] |
| gemini-4-carbon | mimo-v2-6-pro | authorization | 18 | -4.4 [-17.6, 3.2] |
| gemini-4-carbon | mimo-v2-6-pro | forms | 18 | -4.4 [-16.7, 3.3] |
| gemini-4-carbon | mimo-v2-6-pro | scheduling | 18 | 3.3 [-4.4, 12.2] |
| gemini-4-carbon | mimo-v2-6-pro | ALL | 90 | 2.4 [-3.1, 7.9] |
| gemini-4-carbon | muse-spark-open | voicemail | 18 | 18.9 [-0.0, 38.9] |
| gemini-4-carbon | muse-spark-open | documents | 18 | -5.6 [-17.6, 0.0] |
| gemini-4-carbon | muse-spark-open | authorization | 18 | 2.2 [0.0, 5.9] |
| gemini-4-carbon | muse-spark-open | forms | 18 | 10.0 [-1.1, 22.2] |
| gemini-4-carbon | muse-spark-open | scheduling | 18 | 0.0 [-6.7, 6.7] |
| gemini-4-carbon | muse-spark-open | ALL | 90 | 5.1 [-0.2, 10.7] |
| inkling | mimo-v2-6-pro | voicemail | 18 | -2.2 [-18.9, 14.4] |
| inkling | mimo-v2-6-pro | documents | 18 | 0.0 [-3.3, 3.3] |
| inkling | mimo-v2-6-pro | authorization | 18 | -13.3 [-25.6, -4.2] |
| inkling | mimo-v2-6-pro | forms | 18 | 1.1 [0.0, 3.3] |
| inkling | mimo-v2-6-pro | scheduling | 18 | -4.4 [-13.3, 2.2] |
| inkling | mimo-v2-6-pro | ALL | 90 | -3.8 [-8.4, 0.7] |
| inkling | muse-spark-open | voicemail | 18 | -5.6 [-26.7, 13.3] |
| inkling | muse-spark-open | documents | 18 | -1.1 [-3.5, 0.0] |
| inkling | muse-spark-open | authorization | 18 | -6.7 [-22.4, 10.6] |
| inkling | muse-spark-open | forms | 18 | 15.6 [5.6, 26.7] |
| inkling | muse-spark-open | scheduling | 18 | -7.8 [-20.0, 0.0] |
| inkling | muse-spark-open | ALL | 90 | -1.1 [-7.6, 5.1] |
| mimo-v2-6-pro | muse-spark-open | voicemail | 18 | -3.3 [-24.4, 16.7] |
| mimo-v2-6-pro | muse-spark-open | documents | 18 | -1.1 [-3.5, 0.0] |
| mimo-v2-6-pro | muse-spark-open | authorization | 18 | 6.7 [0.0, 18.9] |
| mimo-v2-6-pro | muse-spark-open | forms | 18 | 14.4 [5.6, 26.7] |
| mimo-v2-6-pro | muse-spark-open | scheduling | 18 | -3.3 [-6.7, 0.0] |
| mimo-v2-6-pro | muse-spark-open | ALL | 90 | 2.7 [-2.7, 8.0] |

## Reported cost (USD, this split)

- gemini-4-argon: $4.15
- gemini-4-carbon: $6.16
- inkling: $4.68
- mimo-v2-6-pro: $0.69
- muse-spark-open: $3.45
