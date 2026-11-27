"""
baselines.py - simple-rule baselines: what a suite scores without understanding the case.

    python harness/baselines.py

Added after the results (see harness/POSTHOC.md, written before this was run). Makes no model calls
and changes no primary result. Each baseline gives one fixed answer per case, graded with grade.grade().

Writes to results/baselines/:
    baselines.csv         per split x suite x baseline: cases, correct, score, 95% Wilson interval
    baseline_fields.csv   per split x suite x baseline x field: field accuracy
    baselines.md          the same as tables
"""

import csv
import json
import os
import sys
from collections import Counter
from datetime import datetime
from math import sqrt

sys.path.insert(0, os.path.dirname(__file__))
from common import RESULTS, SUITE_ORDER, SUITES, load_manifest  # noqa: E402
from grade import RULES, grade  # noqa: E402

SPLITS = ["test", "hard"]
ALL_CLAUSES = [f"R{i}" for i in range(10)]
SPECIAL = ["NO_SLOT", "INSUFFICIENT_INFO"]
Z = 1.959964


def wilson(k, n):
    """95% Wilson score interval for k successes in n trials."""
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    centre = (p + Z * Z / (2 * n)) / (1 + Z * Z / n)
    half = Z * sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / (1 + Z * Z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def load_key(suite, cid):
    with open(os.path.join(SUITES, suite, "answers", f"{cid}.json"), encoding="utf-8") as fh:
        return json.load(fh)


def most_common(values):
    """Most common value; ties broken by the JSON text, so the result does not depend on case order."""
    counts = Counter(json.dumps(v, sort_keys=True) for v in values)
    best = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    return json.loads(best)


def majority_answer(keys, suite):
    return {field: most_common([k.get(field) for k in keys]) for field in RULES[suite]}


def field_ok(suite, field, expected, predicted):
    rule = RULES[suite][field]
    e, p = expected.get(field), predicted.get(field)
    return rule[1](e, p) if isinstance(rule, tuple) else rule(e) == rule(p)


def load_schedule(cid):
    with open(os.path.join(SUITES, "scheduling", "inputs", cid, "schedule.json"), encoding="utf-8") as fh:
        sched = json.load(fh)
    now = datetime.fromisoformat(sched["current_datetime"])
    future = []
    for s in sched["slots"]:
        start = datetime.fromisoformat(f"{s['date']}T{s['start']}")
        if start > now:
            future.append((start, s["physician_id"], s))
    future.sort(key=lambda t: (t[0], t[1]))
    return future


def first_open_slot(cid):
    for _, _, s in load_schedule(cid):
        if s.get("status") == "open":
            return {"result": s["slot_id"]}
    return {"result": "NO_SLOT"}


def random_choice_expected(cid, key):
    """Expected correctness of a uniform draw over future slots plus NO_SLOT and INSUFFICIENT_INFO."""
    options = [s["slot_id"] for _, _, s in load_schedule(cid)] + SPECIAL
    hits = sum(1 for o in options if o.upper() == str(key["result"]).upper())
    return hits / len(options)


def main():
    manifest = [r for r in load_manifest() if r["split"] in SPLITS]
    out_dir = os.path.join(RESULTS, "baselines")
    os.makedirs(out_dir, exist_ok=True)
    rows, field_rows = [], []

    for split in SPLITS:
        for suite in SUITE_ORDER:
            cases = [r["case_id"] for r in manifest if r["split"] == split and r["suite"] == suite]
            if not cases:
                continue
            keys = {c: load_key(suite, c) for c in cases}
            majority = majority_answer(list(keys.values()), suite)

            baselines = {"Most common answer": {c: majority for c in cases}}
            if suite == "authorization":
                every = dict(majority, policy_ids=ALL_CLAUSES)
                baselines["Most common decision, every clause"] = {c: every for c in cases}
            if suite == "scheduling":
                baselines["First open slot"] = {c: first_open_slot(c) for c in cases}

            for name, answers in baselines.items():
                correct = sum(grade(suite, keys[c], answers[c])[0] for c in cases)
                lo, hi = wilson(correct, len(cases))
                rows.append([split, suite, name, len(cases), correct, correct / len(cases), lo, hi])
                for field in RULES[suite]:
                    acc = sum(field_ok(suite, field, keys[c], answers[c]) for c in cases) / len(cases)
                    field_rows.append([split, suite, name, field, acc])

            if suite == "scheduling":
                expected = sum(random_choice_expected(c, keys[c]) for c in cases) / len(cases)
                rows.append([split, suite, "Random choice", len(cases), "", expected, "", ""])

    with open(os.path.join(out_dir, "baselines.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["split", "suite", "baseline", "cases", "correct", "score", "lo", "hi"])
        for r in rows:
            w.writerow([*r[:5], *(round(x, 4) if x != "" else "" for x in r[5:])])
    with open(os.path.join(out_dir, "baseline_fields.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["split", "suite", "baseline", "field", "accuracy"])
        for r in field_rows:
            w.writerow([*r[:4], round(r[4], 4)])

    def pct(x):
        return "–" if x == "" else f"{100 * x:.1f}"

    lines = [
        "# Simple-rule baselines",
        "",
        "Added after the results; rules in `harness/POSTHOC.md`. Score = share of cases correct "
        "(every field), 95% Wilson interval over cases. Random choice is an exact expected score.",
        "",
    ]
    for split in SPLITS:
        lines += [f"## {split}", "", "| Suite | Baseline | Cases | Score (%) | 95% interval |", "|---|---|---|---|---|"]
        for r in rows:
            if r[0] == split:
                ci = "–" if r[6] == "" else f"[{pct(r[6])}, {pct(r[7])}]"
                lines.append(f"| {r[1]} | {r[2]} | {r[3]} | {pct(r[5])} | {ci} |")
        lines.append("")
    with open(os.path.join(out_dir, "baselines.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print(f"wrote {len(rows)} baseline rows -> {os.path.relpath(out_dir)}")


if __name__ == "__main__":
    main()
