"""
release.py - build the frozen benchmark in suites/ from the reviewed cases in cases/.

Run from the repository root:
    python cases/tools/release.py

Needs: Pillow, and ffmpeg on the PATH (to convert the voicemails to MP3).

What it does
- Reads cases/case_manifest.csv. Cases with status DROPPED are skipped; every other case must be FINAL.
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

The runner must read only suites/<suite>/prompt.txt and suites/<suite>/inputs/<case>/.
"""
import csv
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageOps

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
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src_path, "-map_metadata", "-1",
                    "-vn", "-ac", "1", "-ar", "44100", "-b:a", "128k", dst_path], check=True)


def find_handwritten(folder, key):
    """key like 'A07' or 'A17-1'; returns the photo path or None (any extension case)."""
    for p in glob.glob(src("rendered", folder, "handwritten", "*")):
        if os.path.basename(p).lower().startswith(key.lower() + "_hand."):
            return p
    return None


def main():
    if shutil.which("ffmpeg") is None:
        sys.exit("ffmpeg not found on PATH")
    with open(src("case_manifest.csv"), newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    bad = [r["case_id"] for r in rows if r["status"] not in ("FINAL", "DROPPED")]
    if bad:
        sys.exit(f"cases not marked FINAL or DROPPED: {bad}")
    rows = [r for r in rows if r["status"] == "FINAL"]

    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)

    vm, au, rq = load("voicemail.json"), load("authorization.json"), load("requisition.json")
    scripts = {c["id"]: c["script"] for c in vm["cases"]}
    requests = {q["id"]: q["text"] for q in load("requests.json")}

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
    for suite, text in prompts.items():
        write(os.path.join(OUT, suite, "prompt.txt"), text)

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
                hand = (find_handwritten("authorization", f"{cid}-{n}") or find_handwritten("authorization", cid)
                        or (find_handwritten("authorization", SHARED_HANDWRITTEN[base]) if base in SHARED_HANDWRITTEN else None))
                if hand:
                    photo(hand, os.path.join(inp, base + ".jpg"))
                else:
                    shutil.copy(src(f), os.path.join(inp, base + ".png"))
                os.makedirs(ref, exist_ok=True)
                shutil.copy(src(os.path.splitext(f)[0] + ".txt"), os.path.join(ref, base + "_text.txt"))

        elif suite == "forms":
            shutil.copy(src(r["inputs"]), os.path.join(inp, f"{cid}.txt"))
            os.makedirs(ref, exist_ok=True)
            shutil.copy(src("rendered", "forms", "answer_keys", f"{cid}_answer.png"), os.path.join(ref, f"{cid}_answer_on_form.png"))

        elif suite == "scheduling":
            write(os.path.join(inp, f"{cid}_request.txt"), requests[cid])
            shutil.copy(src("case_data", "schedule.json"), os.path.join(inp, "schedule.json"))

        else:
            sys.exit(f"unknown suite {suite}")

        write(os.path.join(d, "answers", f"{cid}.json"), json.dumps(json.loads(r["expected"]), ensure_ascii=False, indent=2))
        files = sorted(os.path.relpath(p, OUT).replace(os.sep, "/") for p in glob.glob(os.path.join(inp, "*")))
        manifest.append({"case_id": cid, "suite": suite, "split": r["suggested_split"], "title": r["title"],
                         "family_id": r["family_id"], "patients": r["patients"], "inputs": "|".join(files),
                         "coverage": r["coverage"], "author": r["author"], "reviewer": r["reviewer"],
                         "comments": r.get("comments", "")})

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
