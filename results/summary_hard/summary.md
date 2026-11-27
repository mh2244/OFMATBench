# Results (hard split)

pass@1 = average share of runs correct. 95% CI from a cluster bootstrap over cases (10,000 resamples).
pass^5 = correct in all 5 runs; pass@5 = correct in at least one. Values in %.
ALL covers only the suites a model could run (audio/vision), so compare ALL rows only between models that ran the same suites; the paired table uses shared cases only.

| Model | Suite | Cases | Runs | pass@1 [95% CI] | pass^5 | pass@5 | Unparseable |
|---|---|---|---|---|---|---|---|
| gemini-4-argon | voicemail | 10 | 50 | 50.0 [20.0, 80.0] | 50.0 | 50.0 | 0 |
| gemini-4-argon | documents | 10 | 50 | 90.0 [70.0, 100.0] | 90.0 | 90.0 | 0 |
| gemini-4-argon | authorization | 10 | 50 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| gemini-4-argon | forms | 10 | 50 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| gemini-4-argon | scheduling | 10 | 50 | 90.0 [70.0, 100.0] | 90.0 | 90.0 | 0 |
| gemini-4-argon | ALL | 50 | 250 | 86.0 [76.0, 94.0] | 86.0 | 86.0 | 0 |
| gemini-4-carbon | voicemail | 10 | 50 | 60.0 [30.0, 88.0] | 50.0 | 70.0 | 0 |
| gemini-4-carbon | documents | 10 | 50 | 86.0 [66.0, 100.0] | 80.0 | 90.0 | 1 |
| gemini-4-carbon | authorization | 10 | 50 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| gemini-4-carbon | forms | 10 | 50 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| gemini-4-carbon | scheduling | 10 | 50 | 90.0 [70.0, 100.0] | 90.0 | 90.0 | 1 |
| gemini-4-carbon | ALL | 50 | 250 | 87.2 [77.6, 95.6] | 84.0 | 90.0 | 2 |
| inkling | voicemail | 10 | 50 | 16.0 [0.0, 40.0] | 10.0 | 20.0 | 3 |
| inkling | documents | 10 | 50 | 94.0 [82.0, 100.0] | 90.0 | 100.0 | 0 |
| inkling | authorization | 10 | 50 | 48.0 [24.0, 74.0] | 30.0 | 70.0 | 23 |
| inkling | forms | 10 | 50 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| inkling | scheduling | 10 | 50 | 80.0 [58.0, 100.0] | 70.0 | 90.0 | 0 |
| inkling | ALL | 50 | 250 | 67.6 [55.6, 79.2] | 60.0 | 76.0 | 26 |
| mimo-v2-6-pro | voicemail | 10 | 50 | 42.0 [16.0, 70.0] | 20.0 | 50.0 | 0 |
| mimo-v2-6-pro | documents | 10 | 50 | 88.0 [72.0, 100.0] | 70.0 | 100.0 | 1 |
| mimo-v2-6-pro | authorization | 10 | 50 | 88.0 [74.0, 100.0] | 70.0 | 100.0 | 1 |
| mimo-v2-6-pro | forms | 10 | 50 | 100.0 [100.0, 100.0] | 100.0 | 100.0 | 0 |
| mimo-v2-6-pro | scheduling | 10 | 50 | 94.0 [84.0, 100.0] | 80.0 | 100.0 | 0 |
| mimo-v2-6-pro | ALL | 50 | 250 | 82.4 [72.8, 90.8] | 68.0 | 90.0 | 2 |
| muse-spark-open | voicemail | 10 | 50 | 40.0 [16.0, 64.0] | 10.0 | 60.0 | 0 |
| muse-spark-open | documents | 10 | 50 | 90.0 [78.0, 100.0] | 70.0 | 100.0 | 0 |
| muse-spark-open | authorization | 10 | 50 | 86.0 [64.0, 100.0] | 80.0 | 90.0 | 0 |
| muse-spark-open | forms | 10 | 50 | 98.0 [94.0, 100.0] | 90.0 | 100.0 | 0 |
| muse-spark-open | scheduling | 10 | 50 | 94.0 [82.0, 100.0] | 90.0 | 100.0 | 0 |
| muse-spark-open | ALL | 50 | 250 | 81.6 [72.0, 90.0] | 68.0 | 90.0 | 0 |

## Paired differences (model A − model B, pass@1, percentage points)

| A | B | Suite | Cases | Difference [95% CI] |
|---|---|---|---|---|
| gemini-4-argon | gemini-4-carbon | voicemail | 10 | -10.0 [-32.0, 4.0] |
| gemini-4-argon | gemini-4-carbon | documents | 10 | 4.0 [0.0, 12.0] |
| gemini-4-argon | gemini-4-carbon | authorization | 10 | 0.0 [0.0, 0.0] |
| gemini-4-argon | gemini-4-carbon | forms | 10 | 0.0 [0.0, 0.0] |
| gemini-4-argon | gemini-4-carbon | scheduling | 10 | 0.0 [0.0, 0.0] |
| gemini-4-argon | gemini-4-carbon | ALL | 50 | -1.2 [-6.4, 2.4] |
| gemini-4-argon | inkling | voicemail | 10 | 34.0 [10.0, 64.0] |
| gemini-4-argon | inkling | documents | 10 | -4.0 [-30.0, 18.0] |
| gemini-4-argon | inkling | authorization | 10 | 52.0 [28.0, 76.0] |
| gemini-4-argon | inkling | forms | 10 | 0.0 [0.0, 0.0] |
| gemini-4-argon | inkling | scheduling | 10 | 10.0 [-12.0, 36.0] |
| gemini-4-argon | inkling | ALL | 50 | 18.4 [6.8, 30.0] |
| gemini-4-argon | mimo-v2-6-pro | voicemail | 10 | 8.0 [-24.0, 42.0] |
| gemini-4-argon | mimo-v2-6-pro | documents | 10 | 2.0 [-26.0, 26.0] |
| gemini-4-argon | mimo-v2-6-pro | authorization | 10 | 12.0 [0.0, 26.0] |
| gemini-4-argon | mimo-v2-6-pro | forms | 10 | 0.0 [0.0, 0.0] |
| gemini-4-argon | mimo-v2-6-pro | scheduling | 10 | -4.0 [-24.0, 12.0] |
| gemini-4-argon | mimo-v2-6-pro | ALL | 50 | 3.6 [-6.0, 13.2] |
| gemini-4-argon | muse-spark-open | voicemail | 10 | 10.0 [-22.0, 40.0] |
| gemini-4-argon | muse-spark-open | documents | 10 | -0.0 [-26.0, 20.0] |
| gemini-4-argon | muse-spark-open | authorization | 10 | 14.0 [0.0, 34.0] |
| gemini-4-argon | muse-spark-open | forms | 10 | 2.0 [0.0, 6.0] |
| gemini-4-argon | muse-spark-open | scheduling | 10 | -4.0 [-12.0, 0.0] |
| gemini-4-argon | muse-spark-open | ALL | 50 | 4.4 [-4.4, 13.6] |
| gemini-4-carbon | inkling | voicemail | 10 | 44.0 [18.0, 72.0] |
| gemini-4-carbon | inkling | documents | 10 | -8.0 [-34.0, 14.0] |
| gemini-4-carbon | inkling | authorization | 10 | 52.0 [28.0, 76.0] |
| gemini-4-carbon | inkling | forms | 10 | 0.0 [0.0, 0.0] |
| gemini-4-carbon | inkling | scheduling | 10 | 10.0 [-12.0, 36.0] |
| gemini-4-carbon | inkling | ALL | 50 | 19.6 [7.6, 32.4] |
| gemini-4-carbon | mimo-v2-6-pro | voicemail | 10 | 18.0 [-8.0, 46.0] |
| gemini-4-carbon | mimo-v2-6-pro | documents | 10 | -2.0 [-30.0, 24.0] |
| gemini-4-carbon | mimo-v2-6-pro | authorization | 10 | 12.0 [0.0, 26.0] |
| gemini-4-carbon | mimo-v2-6-pro | forms | 10 | 0.0 [0.0, 0.0] |
| gemini-4-carbon | mimo-v2-6-pro | scheduling | 10 | -4.0 [-24.0, 12.0] |
| gemini-4-carbon | mimo-v2-6-pro | ALL | 50 | 4.8 [-4.0, 13.6] |
| gemini-4-carbon | muse-spark-open | voicemail | 10 | 20.0 [4.0, 38.0] |
| gemini-4-carbon | muse-spark-open | documents | 10 | -4.0 [-28.0, 12.0] |
| gemini-4-carbon | muse-spark-open | authorization | 10 | 14.0 [0.0, 34.0] |
| gemini-4-carbon | muse-spark-open | forms | 10 | 2.0 [0.0, 6.0] |
| gemini-4-carbon | muse-spark-open | scheduling | 10 | -4.0 [-12.0, 0.0] |
| gemini-4-carbon | muse-spark-open | ALL | 50 | 5.6 [-1.6, 13.2] |
| inkling | mimo-v2-6-pro | voicemail | 10 | -26.0 [-48.0, -6.0] |
| inkling | mimo-v2-6-pro | documents | 10 | 6.0 [0.0, 12.0] |
| inkling | mimo-v2-6-pro | authorization | 10 | -40.0 [-58.0, -22.0] |
| inkling | mimo-v2-6-pro | forms | 10 | 0.0 [0.0, 0.0] |
| inkling | mimo-v2-6-pro | scheduling | 10 | -14.0 [-34.0, 0.0] |
| inkling | mimo-v2-6-pro | ALL | 50 | -14.8 [-23.6, -7.2] |
| inkling | muse-spark-open | voicemail | 10 | -24.0 [-48.0, -4.0] |
| inkling | muse-spark-open | documents | 10 | 4.0 [-14.0, 20.0] |
| inkling | muse-spark-open | authorization | 10 | -38.0 [-64.0, -14.0] |
| inkling | muse-spark-open | forms | 10 | 2.0 [0.0, 6.0] |
| inkling | muse-spark-open | scheduling | 10 | -14.0 [-38.0, 4.0] |
| inkling | muse-spark-open | ALL | 50 | -14.0 [-24.0, -4.4] |
| mimo-v2-6-pro | muse-spark-open | voicemail | 10 | 2.0 [-14.0, 20.0] |
| mimo-v2-6-pro | muse-spark-open | documents | 10 | -2.0 [-22.0, 14.0] |
| mimo-v2-6-pro | muse-spark-open | authorization | 10 | 2.0 [-12.0, 16.0] |
| mimo-v2-6-pro | muse-spark-open | forms | 10 | 2.0 [0.0, 6.0] |
| mimo-v2-6-pro | muse-spark-open | scheduling | 10 | 0.0 [-12.0, 12.0] |
| mimo-v2-6-pro | muse-spark-open | ALL | 50 | 0.8 [-5.6, 6.8] |

## Reported cost (USD, this split)

- gemini-4-argon: $2.11
- gemini-4-carbon: $3.81
- inkling: $2.93
- mimo-v2-6-pro: $0.52
- muse-spark-open: $2.36
