"""
grade.py - grade every saved response against the answer keys.

    python harness/grade.py

Reads results/raw/**/run_NN.json and suites/<suite>/answers/<case>.json.
Writes results/scores.csv: one row per model x case x run.

A case is correct only if every field matches. Matching rules are in harness/GRADING.md.
Infrastructure errors are excluded from scoring (and should be re-run); an empty or unparseable
response from the model counts as wrong.
"""

import csv
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import RAW, RESULTS, SUITES, load_manifest  # noqa: E402

NULLS = {"", "null", "none", "n/a", "na", "not stated", "unknown"}


# ------------------------------------------------------------------ parsing
def extract_json(text):
    """Return the model's JSON object, or None. Accepts code fences and text around the JSON;
    if several objects appear, the last one that parses is used (the final answer)."""
    if not text:
        return None
    t = text.strip()
    try:
        v = json.loads(t)
        return v if isinstance(v, dict) else None
    except ValueError:
        pass
    found = None
    for block in re.findall(r"```(?:json)?\s*(.*?)```", t, flags=re.S):
        try:
            v = json.loads(block)
            if isinstance(v, dict):
                found = v
        except ValueError:
            pass
    if found is not None:
        return found
    # scan for balanced {...} spans
    depth, start = 0, None
    in_str = esc = False
    for i, ch in enumerate(t):
        if in_str:
            esc = (ch == "\\") and not esc
            if ch == '"' and not esc:
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}" and depth:
            depth -= 1
            if depth == 0:
                try:
                    v = json.loads(t[start : i + 1])
                    if isinstance(v, dict):
                        found = v
                except ValueError:
                    pass
    return found


# ------------------------------------------------------------------ normalizers
def nul(v):
    if v is None:
        return None
    if isinstance(v, str) and v.strip().lower() in NULLS:
        return None
    return v


def name(v):
    v = nul(v)
    return None if v is None else " ".join(re.sub(r"[^0-9a-z]+", " ", str(v).lower()).split())


def code(v):
    v = nul(v)
    return None if v is None else re.sub(r"\s+", "_", str(v).strip().upper())


def digits(v):
    """Phone and health numbers: compare digits only. Values without digits (MISSING, CONFLICT) compare as codes."""
    v = nul(v)
    if v is None:
        return None
    return re.sub(r"\D", "", str(v)) if re.search(r"\d", str(v)) else code(v)


def exact(v):
    v = nul(v)
    return None if v is None else str(v).strip()


def as_list(v):
    v = nul(v)
    if v is None:
        return []
    return v if isinstance(v, list) else [v]


def set_of(f):
    return lambda v: frozenset(x for x in (f(i) for i in as_list(v)) if x is not None)


def test_name(v):
    v = nul(v)
    if v is None:
        return None
    s = str(v).strip().lower()
    s = re.sub(r"^other\s*:\s*", "", s)
    return re.sub(r"[^0-9a-z]", "", s)


def subset_of_predicted(expected, predicted):
    """policy_ids: every expected clause must be cited; extra clauses are allowed."""
    norm = set_of(code)
    return norm(expected) <= norm(predicted)


# field -> normalizer (equality after normalizing) or a custom comparison
RULES = {
    "voicemail": {
        "intents": set_of(code),
        "caller_name": name,
        "patient_name": name,
        "patient_dob": exact,
        "callback_number": digits,
        "medications": set_of(name),
        "priority": code,
    },
    "documents": {"patient_id": code, "document_type": code, "flags": set_of(code)},
    "authorization": {"decision": code, "policy_ids": ("custom", subset_of_predicted)},
    "forms": {
        "patient_last_name": name,
        "patient_first_names": name,
        "health_number": digits,
        "version_code": code,
        "date_of_birth": exact,
        "sex": code,
        "payer": code,
        "tests": set_of(test_name),
        "vitamin_d": code,
        "psa": code,
    },
    "scheduling": {"result": code},
}


def grade(suite, expected, predicted):
    """Returns (correct, list of wrong fields)."""
    wrong = []
    for field, rule in RULES[suite].items():
        e, p = expected.get(field), predicted.get(field)
        if isinstance(rule, tuple):
            ok = rule[1](e, p)
        else:
            ok = rule(e) == rule(p)
        if not ok:
            wrong.append(field)
    return (not wrong), wrong


# ------------------------------------------------------------------ main
def main():
    meta = {r["case_id"]: r for r in load_manifest()}
    answers = {}
    rows = []
    for path in sorted(glob.glob(os.path.join(RAW, "*", "*", "*", "run_[0-9][0-9].json"))):
        with open(path, encoding="utf-8") as fh:
            rec = json.load(fh)
        suite, cid = rec["suite"], rec["case_id"]
        if cid not in answers:
            with open(os.path.join(SUITES, suite, "answers", f"{cid}.json"), encoding="utf-8") as fh:
                answers[cid] = json.load(fh)
        row = {
            "model": rec["model"],
            "model_id": rec["model_id"],
            "suite": suite,
            "case_id": cid,
            "family_id": meta[cid]["family_id"],
            "split": meta[cid]["split"],
            "run": rec["run"],
            "status": rec["status"],
            "parsed": "",
            "correct": "",
            "wrong_fields": "",
            "latency_s": rec.get("latency_s"),
            "prompt_tokens": "",
            "completion_tokens": "",
            "cost_usd": "",
            "finish_reason": rec.get("finish_reason", ""),
            "benchmark_version": rec.get("benchmark_version", ""),
        }
        u = rec.get("usage") or {}
        row["prompt_tokens"] = u.get("prompt_tokens", "")
        row["completion_tokens"] = u.get("completion_tokens", "")
        row["cost_usd"] = u.get("cost", "")
        if rec["status"] in ("ok", "empty_response"):
            pred = extract_json(rec.get("response_text"))
            row["parsed"] = int(pred is not None)
            if pred is None:
                row["correct"], row["wrong_fields"] = 0, "UNPARSEABLE"
            else:
                ok, wrong = grade(suite, answers[cid], pred)
                row["correct"], row["wrong_fields"] = int(ok), ";".join(wrong)
        rows.append(row)

    os.makedirs(RESULTS, exist_ok=True)
    out = os.path.join(RESULTS, "scores.csv")
    cols = [
        "model",
        "model_id",
        "suite",
        "case_id",
        "family_id",
        "split",
        "run",
        "status",
        "parsed",
        "correct",
        "wrong_fields",
        "latency_s",
        "prompt_tokens",
        "completion_tokens",
        "cost_usd",
        "finish_reason",
        "benchmark_version",
    ]
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    graded = [r for r in rows if r["correct"] != ""]
    infra = len(rows) - len(graded)
    print(
        f"graded {len(graded)} responses ({sum(r['correct'] for r in graded)} correct); "
        f"{infra} infrastructure errors not scored -> {os.path.relpath(out)}"
    )
    if infra:
        print("Re-run the same run.py command to retry the infrastructure errors.")


if __name__ == "__main__":
    main()
