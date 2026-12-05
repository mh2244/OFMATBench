"""
reproduce.py - regenerate every result table and figure from the saved model responses.

    python harness/reproduce.py              # grading, summaries, secondary metrics, added analyses
    python harness/reproduce.py --website    # the same, then render the website (needs Quarto and R)
    python harness/reproduce.py --check      # fail (exit 1) if any data file differs; used by CI

Makes no model calls and needs no API key: everything is computed from results/raw/ and the answer keys
in suites/. All steps use fixed seeds, so a rerun gives the same numbers. At the end the script lists
which output files changed; on an unchanged repository no data file should change. PNG figures may differ
byte for byte across matplotlib versions even when the numbers are the same.

Steps, in order:
    1. grade.py                        results/scores.csv
    2. summarize.py (test, hard)       results/summary/, results/summary_hard/
    3. field_scores.py (test, hard)    secondary metrics in the same folders
    4. baselines.py                    results/baselines/            (added after the results)
    5. medication_posthoc.py           results/posthoc_medication/   (added after the results)
    6. human_scores.py                 results/human_baseline/                (human baseline; skipped if no answers)
    7. quarto render website           website/_site/                (only with --website)
"""

import argparse
import hashlib
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import RAW, RESULTS, ROOT  # noqa: E402

HARNESS = os.path.dirname(os.path.abspath(__file__))
STEPS = [
    ["grade.py"],
    ["summarize.py", "--split", "test"],
    ["summarize.py", "--split", "hard"],
    ["field_scores.py", "--split", "test"],
    ["field_scores.py", "--split", "hard"],
    ["baselines.py"],
    ["medication_posthoc.py"],
    ["human_scores.py"],
]


def output_hashes():
    """SHA-256 of every file under results/ except the raw responses (the inputs)."""
    hashes = {}
    for folder, _, files in os.walk(RESULTS):
        if os.path.abspath(folder).startswith(os.path.abspath(RAW)):
            continue
        for f in files:
            if f.startswith("."):
                continue
            path = os.path.join(folder, f)
            with open(path, "rb") as fh:
                hashes[os.path.relpath(path, ROOT)] = hashlib.sha256(fh.read()).hexdigest()
    return hashes


def run(cmd):
    print("\n$ " + " ".join(cmd), flush=True)
    result = subprocess.run(cmd, cwd=ROOT)
    if result.returncode != 0:
        sys.exit(f"step failed: {' '.join(cmd)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--website", action="store_true", help="also render the website with Quarto")
    ap.add_argument("--check", action="store_true", help="exit with status 1 if any data file changed")
    a = ap.parse_args()

    if not os.path.isdir(RAW):
        sys.exit(f"no saved responses in {os.path.relpath(RAW, ROOT)}")
    before = output_hashes()

    for step in STEPS:
        run([sys.executable, os.path.join(HARNESS, step[0]), *step[1:]])

    if a.website:
        quarto = shutil.which("quarto")
        if quarto is None:
            sys.exit("quarto not found; install it from https://quarto.org or run without --website")
        run([quarto, "render", "website"])

    after = output_hashes()
    changed = sorted(p for p in after if before.get(p) != after[p])
    removed = sorted(p for p in before if p not in after)
    figures = [p for p in changed if p.endswith(".png")]
    data = [p for p in changed if not p.endswith(".png")]
    n_data = sum(1 for p in after if not p.endswith(".png"))
    print()
    if not data and not removed:
        print(f"Done. All {n_data} data files (CSV and Markdown) are identical to the saved versions.")
    else:
        print(f"Done. {len(data)} data files changed or are new, {len(removed)} removed:")
        for p in data:
            print("  changed/new:", p)
        for p in removed:
            print("  removed:    ", p)
    if figures:
        print(
            f"{len(figures)} figures were redrawn with different bytes; this is expected when the "
            "matplotlib version differs, and the numbers behind them are in the data files above."
        )
    if a.check and (data or removed):
        sys.exit("reproduce check failed: data files differ from the saved versions")


if __name__ == "__main__":
    main()
