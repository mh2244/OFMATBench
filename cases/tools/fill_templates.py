"""
fill_templates.py - fill the real form templates in data/templates/ with case data.

Each fill_* function takes a dict and writes a filled PDF. render_png() turns any PDF into a PNG
(the "scanned image" condition). text_document_pdf() lays out a plain-text document (lab report,
consult letter...) on a page so generic documents get a PDF and a PNG too.

Requirements: pip install pypdf reportlab pypdfium2 pdfplumber

Templates used (must be in --templates, default data/templates):
  IPC_PHIPA_request_form.pdf               Request to Access Personal Health Information (IPC)
  ON_HealthAtHome_PHIPA_request_form.pdf   Authorization for Release of Patient PHI
  requisition_form.pdf                     Ontario Laboratory Requisition 4422-84 (2026/04)
  PHQ9-and-GAD7-1.pdf                      PHQ-9 and GAD-7 (no fillable fields: answers are overlaid)
  PHQ_9.pdf                                PHQ-9 (no fillable fields: answers are overlaid)

v1.0 pages carried a small "FICTIONAL TEST DATA" stamp in the bottom margin; STAMP is now empty (no stamp).
"""

import io
import os
import textwrap

from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

STAMP = ""  # v1.0 renders carried "FICTIONAL TEST DATA - OFMATBench"; removed for the hard split (Nov 26)


# ------------------------------------------------------------------ low-level helpers
def _widgets(writer):
    for page in writer.pages:
        for a in page.get("/Annots", []) or []:
            a = a.get_object()
            par = a.get("/Parent")
            t = a.get("/T")
            if par is not None and t is not None:
                name = f"{par.get_object().get('/T')}.{t}"
            elif t is not None:
                name = str(t)
            else:
                name = str(par.get_object().get("/T")) if par is not None else None
            yield page, a, name


def _fill(template, out_pdf, text=None, checks=None, overlay=None, page_size=None):
    """text: {field_name: value}; checks: list of (field_name, export_value);
    overlay: callable(canvas) drawing extra marks (signatures etc.)."""
    text = {k: v for k, v in (text or {}).items() if v not in (None, "")}
    checks = set(checks or [])
    w = PdfWriter()
    w.append(PdfReader(template))
    for page in w.pages:
        if text:
            w.update_page_form_field_values(page, text, auto_regenerate=False)
    for page, a, name in _widgets(w):
        ap = a.get("/AP")
        if not ap or "/N" not in ap:
            continue
        states = [k for k in ap["/N"].keys() if k != "/Off"]
        if len(states) != 1:
            continue
        on = states[0]
        target = a if a.get("/T") is not None else a["/Parent"].get_object()
        if (name, on.lstrip("/")) in checks or (name, "*") in checks:
            a[NameObject("/AS")] = NameObject(on)
            target[NameObject("/V")] = NameObject(on)
        elif (a.get("/FT") or target.get("/FT")) == "/Btn" and name in {c[0] for c in checks}:
            a[NameObject("/AS")] = NameObject("/Off")
    w.set_need_appearances_writer(True)
    # overlay (signatures, stamp, handwritten marks)
    size = page_size or (float(w.pages[0].mediabox.width), float(w.pages[0].mediabox.height))
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=size)
    if overlay:
        overlay(c)
    c.setFont("Helvetica", 6.5)
    c.setFillGray(0.45)
    c.drawCentredString(size[0] / 2 + 60, 8, STAMP)
    c.save()
    buf.seek(0)
    w.pages[0].merge_page(PdfReader(buf).pages[0])
    os.makedirs(os.path.dirname(out_pdf) or ".", exist_ok=True)
    with open(out_pdf, "wb") as fh:
        w.write(fh)
    return out_pdf


def _sig(c, x, y, txt, size=13):
    if txt:
        c.setFont("Times-Italic", size)
        c.setFillColorRGB(0.1, 0.15, 0.45)
        c.drawString(x, y, txt)


def _hand(c, x, y, txt, size=10):
    if txt:
        c.setFont("Helvetica", size)
        c.setFillColorRGB(0.1, 0.15, 0.45)
        c.drawString(x, y, str(txt))


def render_png(pdf_path, png_path, dpi=110):
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(pdf_path)
    doc.init_forms()
    img = doc[0].render(scale=dpi / 72, may_draw_forms=True).to_pil().convert("L")
    img.save(png_path)
    return png_path


# ------------------------------------------------------------------ IPC access request
def fill_ipc_request(d, out_pdf, templates="data/templates"):
    """d keys: custodian, title (Mr/Mrs/Ms/Miss), surname, given, initials, address, unit, city, province,
    postal, phone, evening, sdm {surname, given, initials, address, unit, city, province, postal, phone,
    evening}, description, method (examine/copy), signature, date"""
    P = "F[0].P1[0]."
    f = {P + "text12[0]": d.get("custodian"), P + "box26[0]": d.get("description")}
    keys = ["surname", "given", "initials", "unit", "address", "city", "province", "postal", "phone", "evening"]
    idx = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
    for k, i in zip(keys, idx):
        f[P + f"txtEmpName[{i}]"] = d.get(k)
    s = d.get("sdm") or {}
    for k, i in zip(keys, [10, 11, 12, 14, 13, 15, 16, 17, 18, 19]):
        f[P + f"txtEmpName[{i}]"] = s.get(k)
    titles = {"Mr": "CheckBox1[0]", "Mrs": "CheckBox2[0]", "Ms": "CheckBox2[1]", "Miss": "CheckBox2[2]"}
    checks = []
    if d.get("title") in titles:
        checks.append(("P1[0]." + titles[d["title"]], "1"))
    if d.get("method") == "examine":
        checks.append(("P1[0].CheckBox1[1]", "1"))
    if d.get("method") == "copy":
        checks.append(("P1[0].CheckBox1[2]", "1"))

    def ov(c):
        _sig(c, 92, 177, d.get("signature"))
        _hand(c, 386, 178, d.get("date"))

    return _fill(os.path.join(templates, "IPC_PHIPA_request_form.pdf"), out_pdf, f, checks, ov)


# ------------------------------------------------------------------ Authorization for release
def fill_authorization(d, out_pdf, templates="data/templates"):
    """d keys: releasing, description, description2, requesting, client, concerning (list of
    further_care/legal/insurance/estate/other), other_text, other_text2, method (mail/courier/pickup/
    email/other), method_other, signature, witness, day, month, year"""
    f = {
        "PartyReleasing": d.get("releasing"),
        "Description": d.get("description"),
        "Description2": d.get("description2"),
        "PartyRequesting": d.get("requesting"),
        "Client Name": d.get("client"),
        "SpecifyOther": d.get("other_text"),
        "SpecifyOther2": d.get("other_text2"),
        "Release Other": d.get("method_other"),
        "Document day": d.get("day"),
        "Document Month": d.get("month"),
        "Document Year": d.get("year"),
    }
    cmap = {
        "further_care": "Check Box6",
        "legal": "Check Box7",
        "insurance": "Check Box8",
        "estate": "Check Box9",
        "other": "Check Box10",
    }
    mmap = {
        "mail": "Check Box12",
        "courier": "Check Box13",
        "pickup": "Check Box14",
        "email": "Check Box15",
        "other": "Check Box16",
    }
    checks = [(cmap[k], "Yes") for k in d.get("concerning", [])]
    if d.get("method"):
        checks.append((mmap[d["method"]], "Yes"))

    def ov(c):
        _sig(c, 272, 253, d.get("signature"))
        _sig(c, 150, 210, d.get("witness"))

    return _fill(os.path.join(templates, "ON_HealthAtHome_PHIPA_request_form.pdf"), out_pdf, f, checks, ov)


# ------------------------------------------------------------------ Ontario lab requisition
REQ_TESTS = {  # printed test name -> (field name, export value)
    "Glucose (Random)": ("biochemistry", "ran"),
    "Glucose (Fasting)": ("biochemistry", "fasting"),
    "HbA1C": ("row1.1", "Yes"),
    "Creatinine (eGFR)": ("row1.2", "Yes"),
    "Uric Acid": ("row1.3", "Yes"),
    "Sodium": ("row1.4", "Yes"),
    "Potassium": ("row1.5", "Yes"),
    "ALT": ("row1.6", "Yes"),
    "Alk. Phosphatase": ("row1.7", "Yes"),
    "Bilirubin": ("row1.8", "Yes"),
    "Albumin": ("row1.9", "Yes"),
    "Lipid Assessment": ("row1.13", "Yes"),
    "Albumin / Creatinine Ratio, Urine": ("row1.14", "Yes"),
    "Urinalysis (Chemical)": ("row1.15", "Yes"),
    "CBC": ("hermatology1.0", "fasting"),
    "Prothrombin Time (INR)": ("hermatology1.1", "fasting"),
    "Pregnancy Test (Urine)": ("hermatology1.3", "fasting"),
    "Mononucleosis Screen": ("hermatology1.4", "fasting"),
    "Rubella": ("hermatology1.5", "fasting"),
    "Urine (culture)": ("hermatology1.16", "fasting"),
    "Throat (culture)": ("hermatology1.14", "fasting"),
}
OTHER_ROWS = [
    "Other Tests – one test per line, GC specify source",
    "Other Tests – one test per line, Sputum",
    "Other Tests – one test per line, Throat",
    "Other Tests – one test per line, Wound specify source",
    "Other Tests – one test per line, Urine",
]


def fill_requisition(d, out_pdf, templates="data/templates"):
    """d keys (same as the forms-suite answer key): patient_last_name, patient_first_names, health_number,
    version_code, date_of_birth (YYYY-MM-DD), sex (M/F), payer (OHIP_INSURED/THIRD_PARTY_UNINSURED/WSIB),
    tests (list), vitamin_d, psa (INSURED/UNINSURED/NOT_ORDERED); optional clinician_name, clinician_address,
    clinician_number, cpso, patient_phone, patient_address, clinical_info.
    MISSING/CONFLICT values are left blank on the form."""
    v = lambda k: None if d.get(k) in ("MISSING", "CONFLICT", None) else d.get(k)
    dob = v("date_of_birth")
    f = {
        "name": d.get("clinician_name"),
        "address": d.get("clinician_address"),
        "ClinicianPractitioner Number": d.get("clinician_number"),
        "CPSO  Registration No": d.get("cpso"),
        "Health Number": (v("health_number") or "").replace(" ", "") or None,
        "version": v("version_code"),
        "Patient’s Last Name as per OHIP Card": v("patient_last_name"),
        "patienFname": v("patient_first_names"),
        "patientTelephone": d.get("patient_phone"),
        "Patient’s Address including Postal Code": d.get("patient_address"),
        "Additional Clinical Information eg diagnosis": d.get("clinical_info"),
    }
    if dob:
        f.update({"y_birth2": dob[:4], "m_birth2": dob[5:7], "d_birth2": dob[8:10]})
    checks = []
    payer = {"OHIP_INSURED": "ohip", "THIRD_PARTY_UNINSURED": "un", "WSIB": "wsib"}.get(d.get("payer"))
    if payer:
        checks.append(("checkOne", payer))
    if v("sex") in ("M", "F"):
        checks.append(("sex", v("sex")))
    others = []
    for t in d.get("tests", []):
        if t in REQ_TESTS:
            checks.append(REQ_TESTS[t])
        else:
            others.append(t.replace("Other: ", ""))
    for row, t in zip(OTHER_ROWS, others):
        f[row] = t
    if d.get("vitamin_d") in ("INSURED", "UNINSURED"):
        checks.append(("insuredvitD", "i" if d["vitamin_d"] == "INSURED" else "u"))
    if d.get("psa") in ("INSURED", "UNINSURED"):
        checks.append(("TotalPSA", "T"))
        checks.append(("insuredPSA", "i" if d["psa"] == "INSURED" else "u"))
    return _fill(os.path.join(templates, "requisition_form.pdf"), out_pdf, f, checks)


# ------------------------------------------------------------------ PHQ-9 / GAD-7 overlays
def fill_phq_gad(d, out_pdf, templates="data/templates"):
    """d keys: name, dob, referral_date, phq (9 ints 0-3), gad (7 ints 0-3), phq_difficulty,
    gad_difficulty (0-3), write_totals (bool)"""
    H = 841.92
    cols = [339, 401, 472, 540]
    phq_rows = [149, 169, 187, 205, 223, 247, 280, 324, 364]
    gad_rows = [538, 558, 576, 592, 608, 626, 644]
    diff_x = [322, 385, 447, 512]

    def ov(c):
        c.setFillColorRGB(0.1, 0.15, 0.45)
        c.setFont("Helvetica", 9)
        c.drawString(141, H - 93, d.get("name", ""))
        c.drawString(336, H - 93, d.get("dob", ""))
        c.drawString(478, H - 93, d.get("referral_date", ""))
        c.setFont("Helvetica-Bold", 11)
        for score, top in zip(d.get("phq", []), phq_rows):
            c.drawString(cols[score] + 1.5, H - top - 9, "X")
        for score, top in zip(d.get("gad", []), gad_rows):
            c.drawString(cols[score] + 1.5, H - top - 9, "X")
        c.setFont("Helvetica", 9)
        if d.get("write_totals", True):
            c.drawString(390, H - 410, str(sum(d.get("phq", []))))
            c.drawString(400, H - 681, str(sum(d.get("gad", []))))
        if d.get("phq_difficulty") is not None:
            c.ellipse(diff_x[d["phq_difficulty"]] - 3, H - 462, diff_x[d["phq_difficulty"]] + 50, H - 432)
        if d.get("gad_difficulty") is not None:
            c.ellipse(diff_x[d["gad_difficulty"]] - 3, H - 725, diff_x[d["gad_difficulty"]] + 50, H - 695)

    return _fill(os.path.join(templates, "PHQ9-and-GAD7-1.pdf"), out_pdf, None, None, ov, (595.32, H))


def fill_phq9(d, out_pdf, templates="data/templates"):
    """d keys: name, date, phq (9 ints 0-3), difficulty (0-3), write_total (bool)"""
    H = 792
    cols = [318, 389, 462, 534]
    rows = [233, 274, 315, 355, 396, 443, 489, 542, 595]
    diff_x = [64, 191, 317, 445]

    def ov(c):
        c.setFillColorRGB(0.1, 0.15, 0.45)
        c.setFont("Helvetica", 11)
        c.drawString(74, H - 59, d.get("name", ""))
        c.drawString(396, H - 59, d.get("date", ""))
        c.setFont("Helvetica-Bold", 11)
        for score, top in zip(d.get("phq", []), rows):
            c.drawString(cols[score] + 2.5, H - top - 9, "X")
        if d.get("write_total", True):
            c.setFont("Helvetica", 11)
            c.drawString(515, H - 633, str(sum(d.get("phq", []))))
        if d.get("difficulty") is not None:
            c.setFont("Helvetica-Bold", 11)
            c.drawString(diff_x[d["difficulty"]] + 2.5, H - 720, "X")

    return _fill(os.path.join(templates, "PHQ_9.pdf"), out_pdf, None, None, ov, (612, H))


# ------------------------------------------------------------------ generic text documents
def text_document_pdf(text, out_pdf):
    """Lay out a plain-text document (lab report, consult letter...) on a letter page."""
    os.makedirs(os.path.dirname(out_pdf) or ".", exist_ok=True)
    c = canvas.Canvas(out_pdf, pagesize=letter)
    y = 740
    lines = text.strip("\n").split("\n")
    for i, line in enumerate(lines):
        bold = i == 0
        c.setFont("Courier-Bold" if bold else "Courier", 10.5)
        for part in textwrap.wrap(line, 82) or [""]:
            c.drawString(54, y, part)
            y -= 15
    c.setFont("Helvetica", 6.5)
    c.setFillGray(0.45)
    c.drawCentredString(366, 8, STAMP)
    c.save()
    return out_pdf


# ------------------------------------------------------------------ MedsCheck (image template)
def _ttf(size, italic=False):
    from PIL import ImageFont

    paths = (
        [
            "C:/Windows/Fonts/ariali.ttf",
            "/System/Library/Fonts/Supplemental/Arial Italic.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
        ]
        if italic
        else [
            "C:/Windows/Fonts/arial.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    )
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def find_medscheck_template(templates):
    import glob

    hits = sorted(glob.glob(os.path.join(templates, "MedsCheck*.png")))
    if not hits:
        raise FileNotFoundError(f"No MedsCheck*.png in {templates}")
    return hits[0]


def fill_medscheck(d, out_pdf, templates="data/templates"):
    """Overlay values on the MedsCheck Personal Medication Record screenshot (1594 x 1234 px).
    d keys: service, location, last, first, dob, unit, street_no, street, po_box, city, province, postal,
    phone, interview_date, email, caregiver {last, first, phone}, pcp {last, first, phone, fax}, allergies,
    meds [ {what, why, how, comments} ] (max 4 rows), pharmacy_lines [..], pharmacist, pharmacy_phone,
    signature, completed, pharmacy_fax. Writes out_pdf and a .png next to it."""
    from PIL import Image, ImageDraw

    img = Image.open(find_medscheck_template(templates)).convert("RGB")
    dr = ImageDraw.Draw(img)
    f, small, sig = _ttf(17), _ttf(15), _ttf(22, italic=True)
    ink = (20, 20, 20)
    put = lambda x, y, t, font=f: t and dr.text((x, y), str(t), font=font, fill=ink)
    put(40, 199, d.get("service"))
    put(912, 199, d.get("location"))
    put(40, 287, d.get("last"))
    put(728, 287, d.get("first"))
    put(1312, 287, d.get("dob"))
    for x, k in [
        (36, "unit"),
        (182, "street_no"),
        (327, "street"),
        (764, "po_box"),
        (912, "city"),
        (1200, "province"),
        (1420, "postal"),
    ]:
        put(x, 341, d.get(k))
    put(36, 395, d.get("phone"))
    put(254, 395, d.get("interview_date"))
    put(547, 395, d.get("email"))
    cg, pc = d.get("caregiver") or {}, d.get("pcp") or {}
    put(36, 481, cg.get("last"))
    put(728, 481, cg.get("first"))
    put(1312, 481, cg.get("phone"))
    put(36, 568, pc.get("last"))
    put(547, 568, pc.get("first"))
    put(1057, 568, pc.get("phone"))
    put(1312, 568, pc.get("fax"))
    put(40, 657, d.get("allergies"))
    cols = [32, 506, 834, 1198]
    for row, m in zip([798, 833, 868, 903], d.get("meds", [])[:4]):
        for x, k in zip(cols, ["what", "why", "how", "comments"]):
            put(x, row, m.get(k), small)
    for i, line in enumerate(d.get("pharmacy_lines", [])):
        put(36, 1100 + i * 22, line, small)
    put(490, 1092, d.get("pharmacist"))
    put(1255, 1092, d.get("pharmacy_phone"))
    if d.get("signature"):
        dr.text((495, 1146), d["signature"], font=sig, fill=(20, 30, 110))
    put(910, 1150, d.get("completed"))
    put(1345, 1150, d.get("pharmacy_fax"))
    dr.text((560, 1214), STAMP, font=_ttf(13), fill=(115, 115, 115))
    os.makedirs(os.path.dirname(out_pdf) or ".", exist_ok=True)
    img.save(out_pdf.replace(".pdf", ".png"))
    img.save(out_pdf, "PDF", resolution=150)
    return out_pdf
