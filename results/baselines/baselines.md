# Simple-rule baselines

Added after the results; rules in `harness/POSTHOC.md`. Score = share of cases correct (every field), 95% Wilson interval over cases. Random choice is an exact expected score.

## test

| Suite | Baseline | Cases | Score (%) | 95% interval |
|---|---|---|---|---|
| voicemail | Most common answer | 18 | 0.0 | [0.0, 17.6] |
| documents | Most common answer | 18 | 0.0 | [0.0, 17.6] |
| authorization | Most common answer | 18 | 11.1 | [3.1, 32.8] |
| authorization | Most common decision, every clause | 18 | 33.3 | [16.3, 56.3] |
| forms | Most common answer | 18 | 0.0 | [0.0, 17.6] |
| scheduling | Most common answer | 18 | 16.7 | [5.8, 39.2] |
| scheduling | First open slot | 18 | 11.1 | [3.1, 32.8] |
| scheduling | Random choice | 18 | 0.3 | – |

## hard

| Suite | Baseline | Cases | Score (%) | 95% interval |
|---|---|---|---|---|
| voicemail | Most common answer | 10 | 0.0 | [0.0, 27.8] |
| documents | Most common answer | 10 | 0.0 | [0.0, 27.8] |
| authorization | Most common answer | 10 | 10.0 | [1.8, 40.4] |
| authorization | Most common decision, every clause | 10 | 40.0 | [16.8, 68.7] |
| forms | Most common answer | 10 | 0.0 | [0.0, 27.8] |
| scheduling | Most common answer | 10 | 10.0 | [1.8, 40.4] |
| scheduling | First open slot | 10 | 0.0 | [0.0, 27.8] |
| scheduling | Random choice | 10 | 0.3 | – |
