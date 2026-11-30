"""
summarize.py - scores with uncertainty, from results/scores.csv.

    python harness/summarize.py                 # test split (what goes on the website)
    python harness/summarize.py --split dev     # pilot / debugging
    python harness/summarize.py --split hard    # v1.1 hard split, reported separately

Writes to results/summary/ (test split) or results/summary_<split>/ (dev, hard, all):
    summary.md            tables for the write-up
    by_suite.csv          per model x suite: pass@1 with 95% CI, pass^k, pass@k, parse failures, cost
    per_case.csv          per model x case: runs, correct runs, success fraction
    paired.csv            model-vs-model differences in pass@1 with 95% CI
    fig_case_distribution.png   how often each case is solved across runs (the distribution of outcomes)
    fig_pass_k.png              pass^k (correct every time) and pass@k (correct at least once) vs k

Uncertainty: 95% confidence intervals come from a cluster bootstrap over cases. Each resample draws
case families (linked cases such as A12/A13 move together) with replacement; the repeated runs of a case
stay together, because they are not independent evidence. 10,000 resamples, fixed seed.

pass^k and pass@k use the unbiased estimators from n runs with c correct:
    pass@k = 1 - C(n-c, k) / C(n, k)      pass^k = C(c, k) / C(n, k)
"""

import argparse
import csv
import os
import sys
from collections import defaultdict
from math import comb

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from common import RESULTS, SUITE_ORDER  # noqa: E402

B, SEED = 10000, 20261201


def pass_at(n, c, k):
    return 1.0 - comb(n - c, k) / comb(n, k) if n >= k else np.nan


def pass_hat(n, c, k):
    return comb(c, k) / comb(n, k) if n >= k else np.nan


def cluster_boot(values_by_family, rng):
    """values_by_family: list of arrays (one per family) of per-case values. Returns 2.5/97.5 percentiles
    of the mean over cases."""
    fams = [np.asarray(v, float) for v in values_by_family]
    sums = np.array([v.sum() for v in fams])
    cnts = np.array([len(v) for v in fams])
    idx = rng.integers(0, len(fams), size=(B, len(fams)))
    means = sums[idx].sum(1) / cnts[idx].sum(1)
    return np.percentile(means, [2.5, 97.5])


def fmt(x, lo=None, hi=None):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "–"
    s = f"{100 * x:.1f}"
    return s + (f" [{100 * lo:.1f}, {100 * hi:.1f}]" if lo is not None else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="test", choices=["dev", "test", "hard", "all"])
    a = ap.parse_args()
    rng = np.random.default_rng(SEED)

    with open(os.path.join(RESULTS, "scores.csv"), newline="", encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if r["correct"] != "" and (a.split == "all" or r["split"] == a.split)]
    if not rows:
        sys.exit("no graded rows for this split; run grade.py first")

    # per model x case
    cases = defaultdict(lambda: {"n": 0, "c": 0, "unparsed": 0})
    fam, cost, models = {}, defaultdict(float), []
    for r in rows:
        k = (r["model"], r["suite"], r["case_id"])
        cases[k]["n"] += 1
        cases[k]["c"] += int(r["correct"])
        cases[k]["unparsed"] += int(r["parsed"] == "0")
        fam[r["case_id"]] = r["family_id"]
        if r["cost_usd"] not in ("", None):
            cost[r["model"]] += float(r["cost_usd"])
        if r["model"] not in models:
            models.append(r["model"])
    suites = [s for s in SUITE_ORDER if any(k[1] == s for k in cases)]
    kmax = min(v["n"] for v in cases.values())

    out = os.path.join(RESULTS, "summary" if a.split == "test" else f"summary_{a.split}")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "per_case.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["model", "suite", "case_id", "family_id", "runs", "correct", "success_fraction", "unparseable"])
        for (m, s, c), v in sorted(cases.items()):
            w.writerow([m, s, c, fam[c], v["n"], v["c"], round(v["c"] / v["n"], 4), v["unparsed"]])

    def stats(m, suite_list):
        items = [(c, v) for (mm, s, c), v in cases.items() if mm == m and s in suite_list]
        if not items:
            return None
        by_fam = defaultdict(lambda: defaultdict(list))
        for c, v in items:
            by_fam[fam[c]]["p1"].append(v["c"] / v["n"])
            by_fam[fam[c]]["hat"].append(pass_hat(v["n"], v["c"], kmax))
            by_fam[fam[c]]["at"].append(pass_at(v["n"], v["c"], kmax))
        res = {
            "cases": len(items),
            "runs": sum(v["n"] for _, v in items),
            "unparsed": sum(v["unparsed"] for _, v in items),
        }
        for key in ("p1", "hat", "at"):
            vals = [x for f in by_fam.values() for x in f[key]]
            res[key] = float(np.mean(vals))
            res[key + "_ci"] = cluster_boot([f[key] for f in by_fam.values()], rng)
        return res

    table = []
    for m in models:
        for s in suites + ["ALL"]:
            st = stats(m, suites if s == "ALL" else [s])
            if st:
                table.append((m, s, st))
    with open(os.path.join(out, "by_suite.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(
            [
                "model",
                "suite",
                "cases",
                "runs",
                "pass@1",
                "pass@1_lo",
                "pass@1_hi",
                f"pass^{kmax}",
                f"pass^{kmax}_lo",
                f"pass^{kmax}_hi",
                f"pass@{kmax}",
                f"pass@{kmax}_lo",
                f"pass@{kmax}_hi",
                "unparseable_runs",
            ]
        )
        for m, s, st in table:
            w.writerow(
                [
                    m,
                    s,
                    st["cases"],
                    st["runs"],
                    *(round(x, 4) for key in ("p1", "hat", "at") for x in (st[key], *st[key + "_ci"])),
                    st["unparsed"],
                ]
            )

    # paired differences in pass@1 (same cases)
    paired = []
    for i, m1 in enumerate(models):
        for m2 in models[i + 1 :]:
            for s in suites + ["ALL"]:
                ss = suites if s == "ALL" else [s]
                common = [c for (m, su, c) in cases if m == m1 and su in ss and (m2, su, c) in cases]
                if not common:
                    continue
                by_fam = defaultdict(list)
                for c in common:
                    su = next(x for x in ss if (m1, x, c) in cases)
                    a1, a2 = cases[(m1, su, c)], cases[(m2, su, c)]
                    by_fam[fam[c]].append(a1["c"] / a1["n"] - a2["c"] / a2["n"])
                d = float(np.mean([x for v in by_fam.values() for x in v]))
                lo, hi = cluster_boot(list(by_fam.values()), rng)
                paired.append((m1, m2, s, len(common), d, lo, hi))
    with open(os.path.join(out, "paired.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["model_a", "model_b", "suite", "cases", "diff_pass@1", "lo", "hi", "ci_excludes_zero"])
        for p in paired:
            w.writerow([*p[:4], *(round(x, 4) for x in p[4:]), int(p[5] > 0 or p[6] < 0)])

    # figures
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import matplotlib.ticker  # noqa: F401

        fig, axes = plt.subplots(
            len(models), len(suites), figsize=(2.6 * len(suites), 2.2 * len(models)), squeeze=False, sharey=True
        )
        bins = np.linspace(0, 1, 11)
        for i, m in enumerate(models):
            for j, s in enumerate(suites):
                ax = axes[i][j]
                fr = [v["c"] / v["n"] for (mm, ss, c), v in cases.items() if mm == m and ss == s]
                if fr:
                    ax.hist(fr, bins=bins, color="#4C72B0", edgecolor="white")
                else:
                    ax.text(0.5, 0.5, "not run", ha="center", va="center", transform=ax.transAxes, color="grey")
                if i == 0:
                    ax.set_title(s, fontsize=10)
                if j == 0:
                    ax.set_ylabel(f"{m}\ncases", fontsize=9)
                if i == len(models) - 1:
                    ax.set_xlabel("fraction of runs correct", fontsize=8)
                ax.tick_params(labelsize=8)
        fig.suptitle(f"Per-case success across runs ({a.split} split)", fontsize=11)
        fig.tight_layout()
        fig.savefig(os.path.join(out, "fig_case_distribution.png"), dpi=150)
        plt.close(fig)

        fig, ax = plt.subplots(figsize=(6, 4))
        ks = np.arange(1, kmax + 1)
        for m in models:
            vs = [v for (mm, _, _), v in cases.items() if mm == m]
            (line,) = ax.plot(ks, [np.mean([pass_at(v["n"], v["c"], k) for v in vs]) for k in ks], label=f"{m} pass@k")
            ax.plot(
                ks,
                [np.mean([pass_hat(v["n"], v["c"], k) for v in vs]) for k in ks],
                "--",
                color=line.get_color(),
                label=f"{m} pass^k",
            )
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
        ax.set_xlabel("k (runs)")
        ax.set_ylabel("share of cases")
        ax.set_ylim(0, 1)
        ax.set_title("Correct at least once (pass@k) vs every time (pass^k)", fontsize=10)
        ax.legend(fontsize=7)
        fig.tight_layout()
        fig.savefig(os.path.join(out, "fig_pass_k.png"), dpi=150)
        plt.close(fig)
    except ImportError:
        print("matplotlib not installed: figures skipped")

    # markdown
    L = [
        f"# Results ({a.split} split)",
        "",
        f"pass@1 = average share of runs correct. 95% CI from a cluster bootstrap over cases ({B:,} resamples).",
        f"pass^{kmax} = correct in all {kmax} runs; pass@{kmax} = correct in at least one. Values in %.",
        "ALL covers only the suites a model could run (audio/vision), so compare ALL rows only between models "
        "that ran the same suites; the paired table uses shared cases only.",
        "",
        f"| Model | Suite | Cases | Runs | pass@1 [95% CI] | pass^{kmax} | pass@{kmax} | Unparseable |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for m, s, st in table:
        L.append(
            f"| {m} | {s} | {st['cases']} | {st['runs']} | {fmt(st['p1'], *st['p1_ci'])} | "
            f"{fmt(st['hat'])} | {fmt(st['at'])} | {st['unparsed']} |"
        )
    if paired:
        L += [
            "",
            "## Paired differences (model A − model B, pass@1, percentage points)",
            "",
            "| A | B | Suite | Cases | Difference [95% CI] |",
            "|---|---|---|---|---|",
        ]
        for m1, m2, s, n, d, lo, hi in paired:
            L.append(f"| {m1} | {m2} | {s} | {n} | {fmt(d, lo, hi)} |")
    if cost:
        L += ["", "## Reported cost (USD, this split)", ""] + [f"- {m}: ${c:.2f}" for m, c in cost.items()]
    with open(os.path.join(out, "summary.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))
    print(f"\nwritten to {os.path.relpath(out)}/")


if __name__ == "__main__":
    main()
