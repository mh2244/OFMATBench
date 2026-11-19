# Decisions

Record each decision with a date so the group can see what is settled.

## Settled (Nov 18, 2026)

- **Theme:** Ontario family medicine administrative / front-desk tasks.
- **Scope:** Ontario only (rules differ by province). All patients fictional; no real data.
- **Rules in the prompt:** policy and billing excerpts are pasted into prompts rather than relying on model memory.
- **Design:** GardenBench-style. Short tests, mostly pass/fail grading with fixed answer labels.
- **Access:** plain API calls with web search and tools turned off.
- **Leakage:** repository private while the benchmark is in progress; no copied public cases.
- **Metrics:** accuracy per suite, cost, latency, repeated runs (pass@k / pass^k), uncertainty.

## To decide

- [ ] Final number of suites (notes say 3–4 in one place, 11 in another; professor asked for 10–11)
- [ ] Benchmark name (repo says OFMATBench, paper says CAMBench)
- [ ] Paper vs. website
- [ ] Which models, how many, how many runs per model
- [ ] Tests per suite (suggest 8–10)
- [ ] Whether to include the transcribe-then-reason condition (Cohere Transcribe → Command A+)
- [ ] Owner for each suite
