# Dose-insensitive medication scoring (added after the results)

Rules in `harness/POSTHOC.md`. pass@1 (%) with 95% cluster-bootstrap intervals. The frozen rule is the primary result.

## test

| Model | Scope | Frozen rule | A: dose removed | B: dose and form removed |
|---|---|---|---|---|
| gemini-4-argon | voicemail | 77.8 [55.6, 94.4] | 77.8 [55.6, 94.4] | 77.8 [55.6, 94.4] |
| gemini-4-argon | ALL | 92.7 [87.0, 97.5] | 92.7 [86.9, 97.6] | 92.7 [87.0, 97.7] |
| gemini-4-carbon | voicemail | 80.0 [61.1, 94.4] | 80.0 [61.1, 96.7] | 80.0 [61.1, 94.4] |
| gemini-4-carbon | ALL | 91.1 [84.9, 96.2] | 91.1 [85.0, 96.2] | 91.1 [84.9, 96.4] |
| inkling | voicemail | 55.6 [36.7, 74.4] | 55.6 [36.7, 74.4] | 55.6 [35.6, 74.4] |
| inkling | ALL | 84.9 [78.2, 91.1] | 84.9 [78.0, 91.0] | 84.9 [78.0, 91.0] |
| mimo-v2-6-pro | voicemail | 57.8 [38.9, 75.6] | 57.8 [38.9, 75.6] | 57.8 [38.9, 75.6] |
| mimo-v2-6-pro | ALL | 88.7 [82.7, 93.9] | 88.7 [82.9, 93.8] | 88.7 [82.7, 94.0] |
| muse-spark-open | voicemail | 61.1 [42.2, 78.9] | 61.1 [42.2, 78.9] | 61.1 [42.2, 78.9] |
| muse-spark-open | ALL | 86.0 [79.8, 91.6] | 86.0 [79.8, 91.7] | 86.0 [79.8, 91.6] |

Voicemail responses with a wrong medications field: Frozen rule: 42 of 450, A: dose removed: 42 of 450, B: dose and form removed: 42 of 450.

## hard

| Model | Scope | Frozen rule | A: dose removed | B: dose and form removed |
|---|---|---|---|---|
| gemini-4-argon | voicemail | 50.0 [20.0, 80.0] | 68.0 [38.0, 96.0] | 76.0 [48.0, 98.0] |
| gemini-4-argon | ALL | 86.0 [76.0, 94.0] | 89.6 [80.8, 97.2] | 91.2 [83.2, 97.6] |
| gemini-4-carbon | voicemail | 60.0 [32.0, 88.0] | 76.0 [52.0, 96.0] | 84.0 [62.0, 100.0] |
| gemini-4-carbon | ALL | 87.2 [78.0, 95.6] | 90.4 [82.4, 97.2] | 92.0 [84.8, 98.0] |
| inkling | voicemail | 16.0 [0.0, 38.0] | 22.0 [4.0, 44.0] | 22.0 [4.0, 44.0] |
| inkling | ALL | 67.6 [55.6, 79.2] | 68.8 [56.8, 79.6] | 68.8 [57.2, 80.0] |
| mimo-v2-6-pro | voicemail | 42.0 [16.0, 70.0] | 52.0 [24.0, 78.0] | 52.0 [24.0, 80.0] |
| mimo-v2-6-pro | ALL | 82.4 [73.2, 90.8] | 84.4 [75.6, 92.0] | 84.4 [75.6, 92.4] |
| muse-spark-open | voicemail | 40.0 [16.0, 64.0] | 46.0 [20.0, 70.0] | 46.0 [20.0, 70.0] |
| muse-spark-open | ALL | 81.6 [71.6, 90.4] | 82.8 [73.6, 90.8] | 82.8 [73.6, 91.2] |

Voicemail responses with a wrong medications field: Frozen rule: 63 of 247, A: dose removed: 32 of 247, B: dose and form removed: 18 of 247.
