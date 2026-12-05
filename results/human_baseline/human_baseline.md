# Human baseline

Collected after the model results with the forms from `harness/human_packet.py`; graded by `harness/human_scores.py` with the rules in `harness/GRADING.md`. Score = share of cases with every field correct. Model columns are pass@1 on the same cases. Values in %.

| Suite | Split | Rule | Cases | Participants | Human mean (min–max) | gemini-4-argon | gemini-4-carbon | inkling | mimo-v2-6-pro | muse-spark-open |
|---|---|---|---|---|---|---|---|---|---|---|
| voicemail | test | frozen | 9 | 1 | 0.0 (0.0–0.0) | 88.9 | 88.9 | 66.7 | 66.7 | 86.7 |
| voicemail | test | dose_insensitive | 9 | 1 | 0.0 (0.0–0.0) | 88.9 | 88.9 | 66.7 | 66.7 | 86.7 |
| voicemail | hard | frozen | 5 | 1 | 0.0 (0.0–0.0) | 60.0 | 64.0 | 12.0 | 36.0 | 44.0 |
| voicemail | hard | dose_insensitive | 5 | 1 | 0.0 (0.0–0.0) | 92.0 | 92.0 | 20.0 | 56.0 | 56.0 |
| documents | test | frozen | 9 | 1 | 100.0 (100.0–100.0) | 100.0 | 100.0 | 100.0 | 97.8 | 100.0 |
| documents | hard | frozen | 5 | 1 | 60.0 (60.0–60.0) | 80.0 | 72.0 | 100.0 | 92.0 | 84.0 |
| scheduling | test | frozen | 8 | 1 | 100.0 (100.0–100.0) | 100.0 | 100.0 | 90.0 | 95.0 | 100.0 |
| scheduling | hard | frozen | 5 | 1 | 80.0 (80.0–80.0) | 100.0 | 100.0 | 80.0 | 100.0 | 100.0 |

## By participant

| Participant | Suite | Split | Correct | Score [95% Wilson] | Median seconds per case |
|---|---|---|---|---|---|
| C1 | voicemail | test | 0 of 9 | 0.0 [0.0, 29.9] | 103 |
| C1 | voicemail | hard | 0 of 5 | 0.0 [0.0, 43.5] | 99 |
| C1 | documents | test | 9 of 9 | 100.0 [70.1, 100.0] | 137 |
| C1 | documents | hard | 3 of 5 | 60.0 [23.1, 88.2] | 118 |
| C1 | scheduling | test | 8 of 8 | 100.0 [67.6, 100.0] | 98.0 |
| C1 | scheduling | hard | 4 of 5 | 80.0 [37.5, 96.4] | 86 |
