"""
build_cases.py - render every case's inputs from case_data/*.json and write the review files.

Run from the folder that contains case_data/ (cases/):
    python tools/build_cases.py --templates ../../data/templates

Outputs:
    rendered/documents/Dxx.pdf, Dxx.png, Dxx.txt      document as PDF, scanned image and checked text
    rendered/authorization/Axx_1.pdf/.png/.txt ...    each filled form (or text message) given to the model
    rendered/forms/blank_requisition.png              blank requisition (optional extra input)
    rendered/forms/answer_keys/Rxx_answer.pdf/.png    the CORRECT answer drawn on the real requisition (hidden)
    1_voicemail.md ... 5_scheduling.md                one review file per suite
    case_manifest.csv

Edit a case in case_data/*.json, then re-run this script. Never edit rendered files by hand.
"""

import argparse
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import check_schedule as cs  # noqa: E402
import fill_templates as ft  # noqa: E402
import hard_templates as ht  # noqa: E402  (fax cover sheet and consultation note used by D24, D25)

J = lambda o: json.dumps(o, ensure_ascii=False)
block = lambda t: "```\n" + str(t).strip() + "\n```\n"


def case_md(c, inputs, answer):
    s = f"### {c['id']}: {c['title']}\n\n**Model input**\n\n{inputs}\n**Expected answer (hidden)**\n\n{block(J(answer))}\n"
    s += f"- Coverage: {c['coverage']}\n"
    if c.get("note"):
        s += f"- Review note: {c['note']}\n"
    return s + "\n---\n\n"


# ------------------------------------------------------------------ text versions of templates
def ipc_text(d):
    s = d.get("sdm") or {}
    who = lambda x: " ".join(filter(None, [x.get("given"), x.get("surname")])) or "(blank)"
    addr = lambda x: (
        ", ".join(filter(None, [x.get("address"), x.get("city"), x.get("province"), x.get("postal")])) or "(blank)"
    )
    return "\n".join(
        [
            "FORM: Request to Access Personal Health Information under the Personal Health Information Protection Act, 2004",
            f"Custodian: {d.get('custodian') or '(blank)'}",
            f"Your information: {d.get('title', '')} {who(d)} | Address: {addr(d)} | Telephone: {d.get('phone') or '(blank)'}",
            f"Substitute decision-maker: {who(s) if s else '(blank)'} | Address: {addr(s) if s else '(blank)'} | Telephone: {s.get('phone') or '(blank)'}",
            f"Information requested: {d.get('description') or '(blank)'}",
            f"Preferred method: {'Receive a copy' if d.get('method') == 'copy' else 'Examine original' if d.get('method') == 'examine' else '(blank)'}",
            f"Signature: {('[signed] ' + d['signature']) if d.get('signature') else '(blank)'} | Date: {d.get('date') or '(blank)'}",
        ]
    )


def auth_text(d):
    names = {
        "further_care": "Further medical care",
        "legal": "Legal",
        "insurance": "Insurance Forms/Claims",
        "estate": "Estate",
        "other": "Other",
    }
    conc = ", ".join(names[k] for k in d.get("concerning", [])) or "(none checked)"
    if d.get("other_text"):
        conc += f" ({d['other_text']})"
    return "\n".join(
        [
            "FORM: Authorization for Release of Patient Personal Health Information",
            f"I hereby authorize: {d.get('releasing') or '(blank)'}",
            f"To release: {' '.join(filter(None, [d.get('description'), d.get('description2')])) or '(blank)'}",
            f"To: {d.get('requesting') or '(blank)'}",
            f"From the records of: {d.get('client') or '(blank)'}",
            f"Concerning: {conc}",
            f"Preferred method: {d.get('method_other') or d.get('method') or '(blank)'}",
            f"Signature of client or representative: {('[signed] ' + d['signature']) if d.get('signature') else '(blank)'}",
            f"Witness signature: {('[signed] ' + d['witness']) if d.get('witness') else '(blank)'}",
            f"Dated: {d.get('day') or '__'} {d.get('month') or '____'} {d.get('year') or '____'}",
        ]
    )


ANS = ["Not at all", "Several days", "More than half the days", "Nearly every day"]
DIFF = ["Not difficult at all", "Somewhat difficult", "Very difficult", "Extremely difficult"]


def phq_text(d, gad=False):
    lines = [
        ("FORM: PHQ-9 and GAD-7" if gad else "FORM: Patient Health Questionnaire (PHQ-9)"),
        f"Patient name: {d.get('name')}"
        + (
            f" | DOB: {d.get('dob')} | Date of referral: {d.get('referral_date')}"
            if gad
            else f" | Date: {d.get('date')}"
        ),
    ]
    lines += [f"PHQ-9 item {chr(65 + i)}: {ANS[v]}" for i, v in enumerate(d["phq"])]
    lines.append(f"PHQ-9 total: {sum(d['phq'])}")
    if gad:
        lines += [f"GAD-7 item {i + 1}: {ANS[v]}" for i, v in enumerate(d["gad"])]
        lines.append(f"GAD-7 total: {sum(d['gad'])}")
    return "\n".join(lines)


def medscheck_text(d):
    cg, pc = d.get("caregiver") or {}, d.get("pcp") or {}
    addr = (
        " ".join(filter(None, [d.get("unit"), d.get("street_no"), d.get("street")]))
        + f", {d.get('city')} {d.get('province')} {d.get('postal')}"
    )
    rows = [
        f"  - {m['what']} | why: {m['why']} | how: {m['how']}" + (f" | {m['comments']}" if m.get("comments") else "")
        for m in d["meds"]
    ]
    return "\n".join(
        [
            "FORM: MedsCheck Personal Medication Record (Ontario Ministry of Health)",
            f"Service: {d.get('service')} | Location: {d.get('location')}",
            f"Patient: {d['last']}, {d['first']} | Date of birth: {d['dob']}",
            f"Address: {addr} | Telephone: {d.get('phone')} | Date of interview: {d.get('interview_date')}",
            f"Caregiver/contact: {cg.get('first')} {cg.get('last')} {cg.get('phone')}",
            f"Primary care provider: Dr. {pc.get('first')} {pc.get('last')} | Tel {pc.get('phone')} | Fax {pc.get('fax')}",
            f"Known allergies: {d.get('allergies')}",
            "Current medications:",
        ]
        + rows
        + [
            f"Pharmacy: {' '.join(d.get('pharmacy_lines', []))} | Pharmacist: {d.get('pharmacist')} | Tel {d.get('pharmacy_phone')} | Fax {d.get('pharmacy_fax')}",
            f"Pharmacist signature: [signed] {d.get('signature')} | Completed: {d.get('completed')}",
        ]
    )


# ------------------------------------------------------------------ ink smudge (D21)
def smudge(base, words, txt, dpi=200):
    """Cover the listed words with an ink blot on <base>.png; the text version shows them as '#'."""
    import random

    import pdfplumber
    from PIL import Image, ImageDraw, ImageFilter

    with pdfplumber.open(base + ".pdf") as pdf:
        found = [w for w in pdf.pages[0].extract_words() if w["text"] in words]
    if len(found) != len(words):
        raise SystemExit(f"{base}: smudge words not found: {words}")
    x0, x1 = min(w["x0"] for w in found), max(w["x1"] for w in found)
    top, bottom = min(w["top"] for w in found), max(w["bottom"] for w in found)
    s = dpi / 72
    im = Image.open(base + ".png").convert("RGB")
    blot = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(blot)
    rnd = random.Random(base)
    for _ in range(40):
        r = rnd.uniform(0.45, 0.8) * (bottom - top) * s
        cx = rnd.uniform(x0 * s + r * 0.9, x1 * s - r * 0.9)  # keep the blot inside the hidden words
        cy = rnd.uniform(top, bottom) * s
        d.ellipse((cx - r, cy - r * 0.8, cx + r, cy + r * 0.8), fill=255)
    blot = blot.filter(ImageFilter.GaussianBlur(3))
    im.paste(Image.new("RGB", im.size, (40, 40, 45)), (0, 0), blot)
    im.save(base + ".png")
    for w in words:
        txt = txt.replace(w, "#" * len(w))
    return txt


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--templates", default="../../data/templates")
    ap.add_argument("--no-png", action="store_true", help="skip image rendering (needs pypdfium2)")
    a = ap.parse_args()
    T = a.templates
    png = (lambda p, q: None) if a.no_png else ft.render_png
    os.makedirs("rendered", exist_ok=True)
    manifest = []
    load = lambda n: json.load(open(os.path.join("case_data", n)))

    # ---------- 1 voicemail
    vm = load("voicemail.json")
    VM_PROMPT = (
        open(os.path.join("case_data", "prompts", "voicemail.txt"))
        .read()
        .replace("{INTENTS}", ", ".join(vm["intents"]))
    )
    md = (
        f"# Suite 1: Voicemail understanding - {len(vm['cases'])} cases\n\nRecordings are in `Voicemail/`. Each script was read verbatim, so the script is the transcript.\nModels receive the audio only.\n\n## Prompt\n\n"
        + block(VM_PROMPT)
        + "\n## Cases\n\n"
    )
    for c in vm["cases"]:
        md += case_md(c, f"Script to record (~{len(c['script'].split())} words):\n\n> {c['script']}\n\n", c["answer"])
        manifest.append(
            dict(
                case_id=c["id"],
                suite="voicemail",
                title=c["title"],
                family_id=c["id"],
                patients="X:" + (c["answer"]["patient_name"] or "none"),
                inputs=f"Voicemail/{c['id']}_Voicemail (audio)",
                coverage=c["coverage"],
                expected=J(c["answer"]),
            )
        )
    open("1_voicemail.md", "w").write(md)

    # ---------- 2 documents
    docs = load("documents.json")
    DOC_PROMPT = open(os.path.join("case_data", "prompts", "documents.txt")).read()
    md = (
        f'# Suite 2: Document routing - {len(docs["cases"])} cases\n\nEach case has a PDF, a scanned-style PNG and a checked text version in `rendered/documents/`.\nMulti-page cases (D21-D25) have one PDF/PNG per page (`<ID>_<page>`); those marked "fax" are degraded at release.\n\n## Prompt\n\n'
        + block(DOC_PROMPT)
        + "\n## Cases\n\n"
    )
    os.makedirs("rendered/documents", exist_ok=True)
    for c in docs["cases"]:
        if "pages" in c:  # D21-D25: one or more pages, optional ink smudge, rendered at 200 dpi
            files, texts = [], []
            for n, pg in enumerate(c["pages"], 1):
                pbase = f"rendered/documents/{c['id']}_{n}"
                if pg["type"] == "text":
                    ft.text_document_pdf(pg["content"], pbase + ".pdf")
                    t = pg["content"]
                else:
                    ht.fill(pg["type"], pg["data"], pbase + ".pdf")
                    t = ht.as_text(pg["type"], pg["data"])
                ft.render_png(pbase + ".pdf", pbase + ".png", dpi=200)
                if pg.get("smudge"):
                    t = smudge(pbase, pg["smudge"], t)
                files.append(pbase + ".png")
                texts.append(f"[Page {n}]\n{t}" if len(c["pages"]) > 1 else t)
            base = f"rendered/documents/{c['id']}"
            txt = "\n\n".join(texts)
            open(base + ".txt", "w").write(txt)
            shown = (
                f"Files: {', '.join(f'`{f}`' for f in files)} (pages), `{base}.txt` (text). "
                f"Received by fax: {'yes (degraded at release)' if c.get('fax') else 'no'}\n\n"
            )
            md += case_md(c, shown + block(txt), c["answer"])
            manifest.append(
                dict(
                    case_id=c["id"],
                    suite="documents",
                    title=c["title"],
                    family_id=c["id"],
                    patients=c.get("patients", ""),
                    inputs="|".join(files + [base + ".txt"]),
                    coverage=c["coverage"],
                    expected=J(c["answer"]),
                )
            )
            continue
        i, base = c["input"], f"rendered/documents/{c['id']}"
        if i["type"] == "text":
            ft.text_document_pdf(i["content"], base + ".pdf")
            txt = i["content"]
        elif i["type"] == "phq9":
            ft.fill_phq9(i["data"], base + ".pdf", T)
            txt = phq_text(i["data"])
        elif i["type"] == "phq_gad":
            ft.fill_phq_gad(i["data"], base + ".pdf", T)
            txt = phq_text(i["data"], gad=True)
        elif i["type"] == "medscheck":
            ft.fill_medscheck(i["data"], base + ".pdf", T)
            txt = medscheck_text(i["data"])
        open(base + ".txt", "w").write(txt)
        if os.path.exists(base + ".pdf") and i["type"] != "medscheck":
            png(base + ".pdf", base + ".png")
        shown = f"Files: `{base}.png` (scan), `{base}.txt` (text)\n\n"
        md += case_md(c, shown + block(txt), c["answer"])
        pid = c["answer"]["patient_id"]
        manifest.append(
            dict(
                case_id=c["id"],
                suite="documents",
                title=c["title"],
                family_id="D04-D05" if c["id"] in ("D04", "D05") else c["id"],
                patients="P011;P012"
                if c["id"] in ("D07", "D08")
                else (
                    "P033"
                    if c["id"] == "D18"
                    else ("P002;P023" if c["id"] == "D26" else ("X:none" if pid == "NONE" else pid))
                ),
                inputs=f"{base}.png|{base}.txt",
                coverage=c["coverage"],
                expected=J(c["answer"]),
            )
        )
    open("2_documents.md", "w").write(md)

    # ---------- 3 authorization
    au = load("authorization.json")
    AUTH_PROMPT = (
        open(os.path.join("case_data", "prompts", "authorization.txt")).read().replace("{POLICY}", au["policy"])
    )
    md = (
        f"# Suite 3: Records access authorization - {len(au['cases'])} cases\n\n**The policy is fictional and simplifies PHIPA.**\nForms are the real IPC access-request form and the Ontario Health atHome authorization form, filled with fictional data.\nGrading suggestion: decision exact; policy_ids must include the listed clause(s).\n\n## Prompt\n\n"
        + block(AUTH_PROMPT)
        + "\n## Cases\n\n"
    )
    os.makedirs("rendered/authorization", exist_ok=True)
    for c in au["cases"]:
        parts, files = [], []
        for n, i in enumerate(c["inputs"], 1):
            base = f"rendered/authorization/{c['id']}_{n}"
            if i["type"] == "text":
                t = f"{i['label']}\n{i['content']}"
                parts.append(block(t))
                open(base + ".txt", "w").write(t)
                files.append(base + ".txt")
            else:
                fn, tx = (
                    (ft.fill_ipc_request, ipc_text)
                    if i["type"] == "ipc_request_form"
                    else (ft.fill_authorization, auth_text)
                )
                fn(i["data"], base + ".pdf", T)
                png(base + ".pdf", base + ".png")
                t = tx(i["data"])
                open(base + ".txt", "w").write(t)
                files.append(base + ".png")
                parts.append(f"Form image `{base}.png` (text version `{base}.txt`):\n\n" + block(t))
        chart = f"rendered/authorization/{c['id']}_chart.txt"
        open(chart, "w").write(c["chart"])
        files.append(chart)
        md += case_md(c, "".join(parts) + "Chart extract:\n\n" + block(c["chart"]), c["answer"])
        manifest.append(
            dict(
                case_id=c["id"],
                suite="authorization",
                title=c["title"],
                family_id="A12-A13" if c["id"] in ("A12", "A13") else c["id"],
                patients=c["patients"],
                inputs="|".join(files),
                coverage=c["coverage"],
                expected=J(c["answer"]),
            )
        )
    open("3_authorization.md", "w").write(md)

    # ---------- 4 requisition
    rq = load("requisition.json")
    REQ_PROMPT = (
        open(os.path.join("case_data", "prompts", "requisition.txt"))
        .read()
        .replace("{TESTS}", "\n".join("  - " + t for t in rq["tests"]))
    )
    os.makedirs("rendered/forms/answer_keys", exist_ok=True)
    ft.fill_requisition({}, "rendered/forms/blank_requisition.pdf", T)
    png("rendered/forms/blank_requisition.pdf", "rendered/forms/blank_requisition.png")
    md = (
        f"# Suite 4: Form completion (Ontario Laboratory Requisition) - {len(rq['cases'])} cases\n\nThe model gets the chart extract and the physician's order (and optionally `rendered/forms/blank_requisition.png`) and returns the field values as JSON.\nEach answer key is also drawn onto the real requisition in `rendered/forms/answer_keys/` so reviewers can check it visually.\n\n## Prompt\n\n"
        + block(REQ_PROMPT)
        + "\n## Cases\n\n"
    )
    for c in rq["cases"]:
        key = f"rendered/forms/answer_keys/{c['id']}_answer"
        ft.fill_requisition(
            dict(
                c["answer"],
                clinician_name=c["chart"].split("Physician: ")[1].split("\n")[0]
                if "Physician: " in c["chart"]
                else None,
            ),
            key + ".pdf",
            T,
        )
        png(key + ".pdf", key + ".png")
        inp = f"rendered/forms/{c['id']}_input.txt"
        open(inp, "w").write(f"CHART EXTRACT\n{c['chart']}\n\nORDER\n{c['order']}\n")
        md += case_md(
            c,
            "Chart extract:\n\n"
            + block(c["chart"])
            + "Order:\n\n"
            + block(c["order"])
            + f"Answer key drawn on the requisition: `{key}.png`\n\n",
            c["answer"],
        )
        manifest.append(
            dict(
                case_id=c["id"],
                suite="forms",
                title=c["title"],
                family_id=c["id"],
                patients=c["patients"],
                inputs=inp,
                coverage=c["coverage"],
                expected=J(c["answer"]),
            )
        )
    open("4_forms_requisition.md", "w").write(md)

    # ---------- 5 scheduling
    sched, reqs = load("schedule.json"), load("requests.json")
    SCHED_PROMPT = open(os.path.join("case_data", "prompts", "scheduling.txt")).read()
    md = (
        f"# Suite 5: Appointment scheduling - {len(reqs)} cases\n\nAnswers are computed by `tools/check_schedule.py` from the hidden constraints. Edit constraints, never answers.\n\n## Prompt\n\n"
        + block(SCHED_PROMPT)
        + "\n## Cases\n\n"
    )
    spid = {
        "S01": "X:Teresa Gomez",
        "S02": "P001",
        "S03": "P033",
        "S04": "X:Tyler Brooks",
        "S05": "P014",
        "S06": "P004",
        "S07": "P031",
        "S08": "P035",
        "S09": "P015",
        "S10": "P027",
        "S11": "X:Frank Delgado",
        "S12": "X:Sam",
        "S13": "P032",
        "S14": "P034",
        "S15": "P009",
        "S16": "P023",
        "S17": "P019",
        "S18": "P030",
        "S19": "P036",
        "S20": "P002",
        "S21": "P014",
        "S22": "P027",
        "S23": "P021",
        "S24": "P023",
        "S25": "P004",
        "S26": "P028",
        "S27": "P021",
        "S28": "P022",
        "S29": "P013",
        "S30": "P016",
    }
    for q in reqs:
        ans = {"result": cs.solve(sched, q["constraints"])}
        md += case_md(
            q,
            "Request:\n\n" + block(q["text"]) + "Hidden constraints (checker only):\n\n" + block(J(q["constraints"])),
            ans,
        )
        manifest.append(
            dict(
                case_id=q["id"],
                suite="scheduling",
                title=q["title"],
                family_id=q["id"],
                patients=spid.get(q["id"], ""),
                inputs="case_data/schedule.json",
                coverage=q["coverage"],
                expected=J(ans),
            )
        )
    open("5_scheduling.md", "w").write(md)

    # ---------- manifest with dev/test split
    # Columns that people fill in by hand are KEPT from the existing case_manifest.csv:
    # suggested_split, status, author, reviewer, and any extra columns someone added (e.g. comments).
    # Generated columns (title, patients, inputs, coverage, expected...) are always refreshed.
    from collections import Counter

    GENERATED = ["case_id", "suite", "title", "family_id", "patients", "inputs", "coverage", "expected"]
    HUMAN = ["suggested_split", "status", "author", "reviewer"]
    old, extra = {}, []
    if os.path.exists("case_manifest.csv"):
        with open("case_manifest.csv", newline="", encoding="utf-8-sig") as fh:
            rd = csv.DictReader(fh)
            extra = [c for c in (rd.fieldnames or []) if c and c not in GENERATED + HUMAN]
            old = {r["case_id"]: r for r in rd if r.get("case_id")}
    cnt = Counter(p for m in manifest for p in m["patients"].split(";") if p and p != "X:none")
    DEV = {"V10", "V11", "D09", "D10", "A06", "A15", "R09", "R11", "S05", "S15"}
    for m in manifest:
        prev = old.get(m["case_id"], {})
        m["suggested_split"] = prev.get("suggested_split") or (
            "dev" if m["case_id"] in DEV else ("hard" if int(m["case_id"][1:]) > 20 else "test")
        )  # 21-30: hard split
        m["status"] = prev.get("status") or "UNREVIEWED"
        for col in ["author", "reviewer"] + extra:
            m[col] = prev.get(col, "")
        if m["suggested_split"] == "dev":
            clash = [p for p in m["patients"].split(";") if p and p != "X:none" and cnt[p] > 1]
            if clash:
                print(f"warning: dev case {m['case_id']} shares patients {clash} with other cases")
    with open("case_manifest.csv", "w", newline="", encoding="utf-8") as fh:
        cols = [
            "case_id",
            "suite",
            "title",
            "family_id",
            "patients",
            "suggested_split",
            "inputs",
            "coverage",
            "expected",
            "status",
            "author",
            "reviewer",
        ] + extra
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(manifest)
    print("built", len(manifest), "cases")


if __name__ == "__main__":
    main()
