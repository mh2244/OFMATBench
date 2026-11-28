"""
medication_posthoc.py - rescore saved responses with a dose-insensitive medication rule.

    python harness/medication_posthoc.py

Added after the results (see harness/POSTHOC.md, written before this was run). Makes no model calls.
Only the voicemail medications field is compared differently; every other field and suite uses the
rules in grade.py unchanged. The frozen scores in results/scores.csv remain the primary result.

Writes to results/posthoc_medication/:
    by_model.csv          per rule x split x model x scope (voicemail, all suites): pass@1 with 95% CI
    per_case.csv          per rule x split x model x voicemail case: runs, correct runs
    medication_errors.csv per rule x split: parsed voicemail responses with a wrong medications field
    posthoc_medication.md the same as tables
"""

import copy
import csv
import glob
import json
import os
import re
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from common import RAW, RESULTS, SUITE_ORDER, SUITES, load_manifest  # noqa: E402
from grade import RULES, extract_json, name, set_of  # noqa: E402
from summarize import SEED, cluster_boot  # noqa: E402

SPLITS = ["test", "hard"]

NUMBER_WORDS = {
    "zero",
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "eleven",
    "twelve",
    "thirteen",
    "fourteen",
    "fifteen",
    "sixteen",
    "seventeen",
    "eighteen",
    "nineteen",
    "twenty",
    "thirty",
    "forty",
    "fifty",
    "sixty",
    "seventy",
    "eighty",
    "ninety",
    "hundred",
    "thousand",
    "point",
    "half",
}
UNITS = {
    "mg",
    "mcg",
    "ug",
    "g",
    "ml",
    "milligram",
    "milligrams",
    "microgram",
    "micrograms",
    "gram",
    "grams",
    "unit",
    "units",
    "iu",
    "percent",
}
FREQUENCY = {
    "daily",
    "once",
    "twice",
    "a",
    "day",
    "per",
    "every",
    "morning",
    "night",
    "bedtime",
    "od",
    "bid",
    "tid",
    "qid",
    "prn",
}
FORMS = {
    "tablet",
    "tablets",
    "tab",
    "tabs",
    "capsule",
    "capsules",
    "cap",
    "caps",
    "inhaler",
    "puffer",
    "puff",
    "puffs",
    "cream",
    "ointment",
    "drops",
    "patch",
    "spray",
    "syrup",
    "solution",
    "injection",
    "pen",
}
NUMBER_WITH_UNIT = re.compile(r"^\d+(mg|mcg|ug|g|ml|iu)?$")


def strip_tokens(remove):
    """Name normalizer that also drops the given tokens and numbers (with or without a unit attached)."""

    def normalize(v):
        n = name(v)
        if n is None:
            return None
        kept = [t for t in n.split() if t not in remove and not NUMBER_WITH_UNIT.match(t)]
        return " ".join(kept) or None

    return normalize


VARIANTS = {
    "Frozen rule": RULES,
    "A: dose removed": None,
    "B: dose and form removed": None,
}
for label, removed in (
    ("A: dose removed", NUMBER_WORDS | UNITS | FREQUENCY),
    ("B: dose and form removed", NUMBER_WORDS | UNITS | FREQUENCY | FORMS),
):
    rules = copy.copy(RULES)
    rules["voicemail"] = dict(RULES["voicemail"], medications=set_of(strip_tokens(removed)))
    VARIANTS[label] = rules


def grade_with(rules, suite, expected, predicted):
    wrong = []
    for field, rule in rules[suite].items():
        e, p = expected.get(field), predicted.get(field)
        ok = rule[1](e, p) if isinstance(rule, tuple) else rule(e) == rule(p)
        if not ok:
            wrong.append(field)
    return (not wrong), wrong


def main():
    meta = {r["case_id"]: r for r in load_manifest()}
    keys = {}
    # (variant, split, model, suite, case) -> [runs, correct]
    tally = defaultdict(lambda: [0, 0])
    med_errors = defaultdict(int)
    med_parsed = defaultdict(int)

    for path in sorted(glob.glob(os.path.join(RAW, "*", "*", "*", "run_[0-9][0-9].json"))):
        with open(path, encoding="utf-8") as fh:
            rec = json.load(fh)
        cid, suite = rec["case_id"], rec["suite"]
        split = meta[cid]["split"]
        if split not in SPLITS or rec["status"] not in ("ok", "empty_response"):
            continue
        if cid not in keys:
            with open(os.path.join(SUITES, suite, "answers", f"{cid}.json"), encoding="utf-8") as fh:
                keys[cid] = json.load(fh)
        pred = extract_json(rec.get("response_text"))
        for variant, rules in VARIANTS.items():
            if pred is None:
                ok, wrong = False, ["UNPARSEABLE"]
            else:
                ok, wrong = grade_with(rules, suite, keys[cid], pred)
            t = tally[(variant, split, rec["model"], suite, cid)]
            t[0] += 1
            t[1] += int(ok)
            if suite == "voicemail" and pred is not None:
                med_parsed[(variant, split)] += 1
                med_errors[(variant, split)] += int("medications" in wrong)

    out_dir = os.path.join(RESULTS, "posthoc_medication")
    os.makedirs(out_dir, exist_ok=True)
    models = sorted({k[2] for k in tally})
    rng = np.random.default_rng(SEED)

    by_model = []
    for variant in VARIANTS:
        for split in SPLITS:
            for model in models:
                for scope, suites in (("voicemail", ["voicemail"]), ("ALL", SUITE_ORDER)):
                    by_fam = defaultdict(list)
                    for (v, s, m, su, c), (n, k) in tally.items():
                        if v == variant and s == split and m == model and su in suites:
                            by_fam[meta[c]["family_id"]].append(k / n)
                    if not by_fam:
                        continue
                    vals = [x for f in by_fam.values() for x in f]
                    lo, hi = cluster_boot(list(by_fam.values()), rng)
                    by_model.append([variant, split, model, scope, len(vals), float(np.mean(vals)), lo, hi])

    with open(os.path.join(out_dir, "by_model.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["rule", "split", "model", "scope", "cases", "pass@1", "lo", "hi"])
        for r in by_model:
            w.writerow([*r[:5], *(round(x, 4) for x in r[5:])])

    with open(os.path.join(out_dir, "per_case.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["rule", "split", "model", "case_id", "runs", "correct"])
        for (v, s, m, su, c), (n, k) in sorted(tally.items()):
            if su == "voicemail":
                w.writerow([v, s, m, c, n, k])

    with open(os.path.join(out_dir, "medication_errors.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["rule", "split", "parsed_voicemail_responses", "medication_errors"])
        for variant in VARIANTS:
            for split in SPLITS:
                w.writerow([variant, split, med_parsed[(variant, split)], med_errors[(variant, split)]])

    lines = [
        "# Dose-insensitive medication scoring (added after the results)",
        "",
        "Rules in `harness/POSTHOC.md`. pass@1 (%) with 95% cluster-bootstrap intervals. "
        "The frozen rule is the primary result.",
        "",
    ]
    for split in SPLITS:
        lines += [
            f"## {split}",
            "",
            "| Model | Scope | " + " | ".join(VARIANTS) + " |",
            "|---|---|" + "---|" * len(VARIANTS),
        ]
        for model in models:
            for scope in ("voicemail", "ALL"):
                cells = []
                for variant in VARIANTS:
                    r = next(x for x in by_model if x[:4] == [variant, split, model, scope])
                    cells.append(f"{100 * r[5]:.1f} [{100 * r[6]:.1f}, {100 * r[7]:.1f}]")
                lines.append(f"| {model} | {scope} | " + " | ".join(cells) + " |")
        errs = ", ".join(f"{v}: {med_errors[(v, split)]} of {med_parsed[(v, split)]}" for v in VARIANTS)
        lines += ["", f"Voicemail responses with a wrong medications field: {errs}.", ""]
    with open(os.path.join(out_dir, "posthoc_medication.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print(f"wrote {len(by_model)} rows -> {os.path.relpath(out_dir)}")


if __name__ == "__main__":
    main()
