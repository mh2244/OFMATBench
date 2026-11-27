"""
check_schedule.py - enumeration baseline and answer checker for the scheduling suite.

    python check_schedule.py schedule.json requests.json        # prints the answer for every request
    python check_schedule.py schedule.json requests.json --check answers.json   # compares model answers

Each request has a hidden 'constraints' object (the model never sees it, only the text).
Booking rules (must match the prompt given to models):
  1. Current time is schedule.current_datetime; only slots starting strictly after it are bookable.
  2. Routine and form visits take 1 slot (15 min); annual physicals take 2 consecutive open slots
     with the same physician on the same day (lunch breaks consecutiveness).
  3. Book with the patient's own physician unless the patient says any physician is fine.
  4. same_day_reserved slots can only be used for urgent same-day requests, on today's date.
     Urgent same-day requests must be booked today; otherwise NO_SLOT.
  5. Earliest start time wins; ties go to the lowest physician ID (D01 < D02 < D03).
  6. INSUFFICIENT_INFO if the visit type or the physician cannot be determined; NO_SLOT if nothing fits.
Patient constraints (hidden): days, not_before_date, earliest_time, latest_end_time,
exclude_windows ([[start, end], ...]: the visit may not overlap these times).
Answer = slot_id of the first (or only) slot.
"""

import datetime as dt
import json
import sys


def solve(sched, c):
    if not c.get("physician") or not c.get("visit_type"):
        return "INSUFFICIENT_INFO"
    now = dt.datetime.fromisoformat(sched["current_datetime"])
    today = now.date().isoformat()
    slots = sched["slots"]
    by = {(s["physician_id"], s["date"], s["start"]): s for s in slots}
    n = 2 if c["visit_type"] == "physical" else 1
    urgent = c.get("urgent_same_day", False)

    def ok_status(s):
        if s["status"] == "open":
            return True
        return urgent and s["status"] == "same_day_reserved" and s["date"] == today

    cands = sorted(slots, key=lambda s: (s["date"], s["start"], s["physician_id"]))
    for s in cands:
        start = dt.datetime.fromisoformat(f"{s['date']}T{s['start']}")
        if start <= now:
            continue
        if c["physician"] != "ANY" and s["physician_id"] != c["physician"]:
            continue
        if urgent and s["date"] != today:
            continue
        if c.get("days") and s["date"] not in c["days"]:
            continue
        if c.get("not_before_date") and s["date"] < c["not_before_date"]:
            continue
        if c.get("earliest_time") and s["start"] < c["earliest_time"]:
            continue
        end_t = (start + dt.timedelta(minutes=15 * n)).strftime("%H:%M")
        if any(s["start"] < w_end and end_t > w_start for w_start, w_end in c.get("exclude_windows", [])):
            continue  # visit overlaps a time the patient cannot do
        chain, okc = [], True
        for k in range(n):
            t = (start + dt.timedelta(minutes=15 * k)).strftime("%H:%M")
            nxt = by.get((s["physician_id"], s["date"], t))
            if not nxt or not ok_status(nxt):
                okc = False
                break
            chain.append(nxt)
        if not okc:
            continue
        end = (start + dt.timedelta(minutes=15 * n)).strftime("%H:%M")
        if c.get("latest_end_time") and end > c["latest_end_time"]:
            continue
        return s["slot_id"]
    return "NO_SLOT"


if __name__ == "__main__":
    sched = json.load(open(sys.argv[1]))
    reqs = json.load(open(sys.argv[2]))
    key = {r["id"]: solve(sched, r["constraints"]) for r in reqs}
    if "--check" in sys.argv:
        ans = json.load(open(sys.argv[sys.argv.index("--check") + 1]))
        for rid, exp in key.items():
            got = ans.get(rid)
            print(rid, "PASS" if got == exp else "FAIL", "expected", exp, "got", got)
    else:
        for rid, exp in key.items():
            print(rid, exp)
