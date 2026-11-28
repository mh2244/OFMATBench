"""
release.py - build the frozen benchmark in suites/ from the reviewed cases in cases/.

Run from the repository root:
    python cases/tools/release.py              # rebuild everything in suites/
    python cases/tools/release.py --hard-only  # add or rebuild only the hard-split cases (numbered 21-30);
                                               # every v1.0 file in suites/ is left byte-for-byte untouched

Needs: Pillow, and ffmpeg on the PATH (to convert the voicemails to MP3).

What it does
- Reads cases/case_manifest.csv. v1.0 cases must be FINAL or DROPPED. Hard-split cases (suggested_split = hard)
  are released only when FINAL; others are listed and skipped, so a half-reviewed case can't slip into suites/.
- For each suite writes:
    suites/<suite>/prompt.txt            the exact prompt sent to every model
    suites/<suite>/inputs/<case>/        the ONLY files a model may see for that case
    suites/<suite>/answers/<case>.json   answer key (never sent to a model)
    suites/<suite>/reference/<case>...   human-readable extras (never sent): transcripts, text versions
                                         of images, requisition answer keys drawn on the form
- Writes suites/manifest.csv (no answers in it) and suites/checksums.sha256.

Input handling
- Voicemail: every recording is re-encoded to mono 44.1 kHz 128 kb/s MP3 with metadata removed,
  so every model receives the same format.
- Photos of handwritten forms replace the typed rendering of the same form. Phone photos are rotated
  upright (EXIF), shrunk to at most 2000 px on the long side and saved as JPEG without metadata
  (phone EXIF can contain GPS location).
- A13 reuses A12's handwritten form (the two forms are identical; the cases are linked).
- D20 (a landscape MedsCheck form photographed sideways) is turned upright.
- Multi-page documents (cases with "pages" in documents.json, D21-D25) are released as <ID>_<n> per page; a
  handwritten page is cases/rendered/documents/handwritten/<ID>-<n>_Hand.* (or <ID>_Hand.* for a one-page case).
  Documents marked "fax" are degraded to look faxed (tools/degrade.py, fixed seed).
- Use --hard-only after the v1.0 runs: a full release re-encodes every input from the current source, and the
  source of some v1.0 cases was edited after they were run (labels only; see planning/decisions.md).

The runner must read only suites/<suite>/prompt.txt and suites/<suite>/inputs/<case>/.
"""

import argparse
import csv
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageOps

sys.path.insert(0, os.path.dirname(__file__))
from degrade import fax  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CASES = os.path.join(ROOT, "cases")
OUT = os.path.join(ROOT, "suites")
MAX_SIDE = 2000
SHARED_HANDWRITTEN = {"A13_2": "A12"}  # case form -> case whose photo it reuses
ROTATE = {"D20": 90}  # landscape form photographed sideways; degrees counter-clockwise


def src(*p):
    return os.path.join(CASES, *p)


def load(name):
    with open(src("case_data", name), encoding="utf-8") as fh:
        return json.load(fh)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text if text.endswith("\n") else text + "\n")


def photo(src_path, dst_path, rotate=0):
    """Upright, shrunk, metadata-free JPEG."""
    im = ImageOps.exif_transpose(Image.open(src_path)).convert("RGB")
    if rotate:
        im = im.rotate(rotate, expand=True)
    im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    im.save(dst_path, "JPEG", quality=90, optimize=True)


def audio(src_path, dst_path):
    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            src_path,
            "-map_metadata",
            "-1",
            "-vn",
            "-ac",
            "1",
            "-ar",
            "44100",
            "-b:a",
            "128k",
            dst_path,
        ],
        check=True,
    )


def find_handwritten(folder, key):
    """key like 'A07' or 'A17-1'; returns the photo path or None (any extension case)."""
    for p in glob.glob(src("rendered", folder, "handwritten", "*")):
        if os.path.basename(p).lower().startswith(key.lower() + "_hand."):
            return p
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hard-only", action="store_true", help="only (re)build the hard-split cases")
    hard_only = ap.parse_args().hard_only
    with open(src("case_manifest.csv"), newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    is_hard = lambda r: r["suggested_split"] == "hard"  # noqa: E731
    bad = [r["case_id"] for r in rows if not is_hard(r) and r["status"] not in ("FINAL", "DROPPED")]
    if bad:
        sys.exit(f"cases not marked FINAL or DROPPED: {bad}")
    pending = [r["case_id"] for r in rows if is_hard(r) and r["status"] not in ("FINAL", "DROPPED")]
    if pending:
        print(f"skipping {len(pending)} hard-split cases not yet FINAL: {' '.join(pending)}")
    rows = [r for r in rows if r["status"] == "FINAL" and (is_hard(r) or not hard_only)]
    if any(r["suite"] == "voicemail" for r in rows) and shutil.which("ffmpeg") is None:
        sys.exit("ffmpeg not found on PATH")

    kept = []
    if hard_only:
        if not os.path.exists(os.path.join(OUT, "manifest.csv")):
            sys.exit("suites/manifest.csv not found: run a full release first")
        with open(os.path.join(OUT, "manifest.csv"), newline="", encoding="utf-8") as fh:
            old = list(csv.DictReader(fh))
        kept = [m for m in old if m["split"] != "hard"]
        for m in old:  # previously released hard-split cases are removed and rebuilt below
            if m["split"] == "hard":
                d = os.path.join(OUT, m["suite"])
                shutil.rmtree(os.path.join(d, "inputs", m["case_id"]), ignore_errors=True)
                for f in glob.glob(os.path.join(d, "answers", m["case_id"] + ".json")) + glob.glob(
                    os.path.join(d, "reference", m["case_id"] + "_*")
                ):
                    os.remove(f)
    else:
        if os.path.exists(OUT):
            shutil.rmtree(OUT)
        os.makedirs(OUT)

    vm, au, rq = load("voicemail.json"), load("authorization.json"), load("requisition.json")
    scripts = {c["id"]: c["script"] for c in vm["cases"]}
    requests = {q["id"]: q["text"] for q in load("requests.json")}
    paged = {c["id"]: c for c in load("documents.json")["cases"] if "pages" in c}  # D21-D25

    def prompt(name):
        with open(src("case_data", "prompts", name + ".txt"), encoding="utf-8") as fh:
            return fh.read()

    prompts = {
        "voicemail": prompt("voicemail").replace("{INTENTS}", ", ".join(vm["intents"])),
        "documents": prompt("documents"),
        "authorization": prompt("authorization").replace("{POLICY}", au["policy"]),
        "forms": prompt("requisition").replace("{TESTS}", "\n".join("  - " + t for t in rq["tests"])),
        "scheduling": prompt("scheduling"),
    }
    for suite in sorted({r["suite"] for r in rows}):
        write(os.path.join(OUT, suite, "prompt.txt"), prompts[suite])

    manifest = []
    for r in rows:
        cid, suite = r["case_id"], r["suite"]
        d = os.path.join(OUT, suite)
        inp, ref = os.path.join(d, "inputs", cid), os.path.join(d, "reference")
        os.makedirs(inp, exist_ok=True)

        if suite == "voicemail":
            rec = glob.glob(src("Voicemail", f"{cid}_Voicemail.*"))
            if len(rec) != 1:
                sys.exit(f"{cid}: expected one recording, found {rec}")
            audio(rec[0], os.path.join(inp, f"{cid}.mp3"))
            write(os.path.join(ref, f"{cid}_transcript.txt"), scripts[cid])

        elif suite == "documents" and cid in paged:  # one image per page; faxed pages degraded
            pages = [f for f in r["inputs"].split("|") if f.endswith(".png")]
            for n, f in enumerate(pages, 1):
                hand = find_handwritten("documents", f"{cid}-{n}") or (
                    find_handwritten("documents", cid) if len(pages) == 1 else None
                )
                if paged[cid].get("fax"):
                    header = f"RECEIVED BY FAX    P.{n}/{len(pages)}"
                    fax(Image.open(hand or src(f)), seed=sum(map(ord, f"{cid}-{n}")), header=header).save(
                        os.path.join(inp, f"{cid}_{n}.png")
                    )
                elif hand:
                    photo(hand, os.path.join(inp, f"{cid}_{n}.jpg"))
                else:
                    shutil.copy(src(f), os.path.join(inp, f"{cid}_{n}.png"))
            os.makedirs(ref, exist_ok=True)
            shutil.copy(src("rendered", "documents", f"{cid}.txt"), os.path.join(ref, f"{cid}_text.txt"))

        elif suite == "documents":
            hand = find_handwritten("documents", cid)
            if hand:
                photo(hand, os.path.join(inp, f"{cid}.jpg"), ROTATE.get(cid, 0))
            else:
                shutil.copy(src("rendered", "documents", f"{cid}.png"), os.path.join(inp, f"{cid}.png"))
            os.makedirs(ref, exist_ok=True)
            shutil.copy(src("rendered", "documents", f"{cid}.txt"), os.path.join(ref, f"{cid}_text.txt"))

        elif suite == "authorization":
            for f in r["inputs"].split("|"):
                base = os.path.splitext(os.path.basename(f))[0]  # e.g. A07_1, A07_chart
                if f.endswith(".txt"):
                    shutil.copy(src(f), os.path.join(inp, base + ".txt"))
                    continue
                # a filled form: use the handwritten photo if there is one
                n = base.split("_")[1]
                hand = (
                    find_handwritten("authorization", f"{cid}-{n}")
                    or find_handwritten("authorization", cid)
                    or (
                        find_handwritten("authorization", SHARED_HANDWRITTEN[base])
                        if base in SHARED_HANDWRITTEN
                        else None
                    )
                )
                if hand:
                    photo(hand, os.path.join(inp, base + ".jpg"))
                else:
                    shutil.copy(src(f), os.path.join(inp, base + ".png"))
                os.makedirs(ref, exist_ok=True)
                shutil.copy(src(os.path.splitext(f)[0] + ".txt"), os.path.join(ref, base + "_text.txt"))

        elif suite == "forms":
            shutil.copy(src(r["inputs"]), os.path.join(inp, f"{cid}.txt"))
            os.makedirs(ref, exist_ok=True)
            shutil.copy(
                src("rendered", "forms", "answer_keys", f"{cid}_answer.png"),
                os.path.join(ref, f"{cid}_answer_on_form.png"),
            )

        elif suite == "scheduling":
            write(os.path.join(inp, f"{cid}_request.txt"), requests[cid])
            shutil.copy(src("case_data", "schedule.json"), os.path.join(inp, "schedule.json"))

        else:
            sys.exit(f"unknown suite {suite}")

        write(
            os.path.join(d, "answers", f"{cid}.json"),
            json.dumps(json.loads(r["expected"]), ensure_ascii=False, indent=2),
        )
        files = sorted(os.path.relpath(p, OUT).replace(os.sep, "/") for p in glob.glob(os.path.join(inp, "*")))
        manifest.append(
            {
                "case_id": cid,
                "suite": suite,
                "split": r["suggested_split"],
                "title": r["title"],
                "family_id": r["family_id"],
                "patients": r["patients"],
                "inputs": "|".join(files),
                "coverage": r["coverage"],
                "author": r["author"],
                "reviewer": r["reviewer"],
                "comments": r.get("comments", ""),
            }
        )

    manifest = kept + manifest
    if not manifest:
        sys.exit("nothing to release")
    with open(os.path.join(OUT, "manifest.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(manifest[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(manifest)

    shutil.copy(src("tools", "SUITES_README.md"), os.path.join(OUT, "README.md"))

    lines = []
    for p in sorted(glob.glob(os.path.join(OUT, "**", "*"), recursive=True)):
        if os.path.isfile(p) and not p.endswith("checksums.sha256"):
            with open(p, "rb") as fh:
                lines.append(f"{hashlib.sha256(fh.read()).hexdigest()}  {os.path.relpath(p, OUT).replace(os.sep, '/')}")
    write(os.path.join(OUT, "checksums.sha256"), "\n".join(lines))

    from collections import Counter

    print("released", len(manifest), "cases:", dict(Counter((m["suite"], m["split"]) for m in manifest)))


if __name__ == "__main__":
    main()
