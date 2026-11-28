"""
hard_templates.py - two simple blank forms used by the hard set, and typed fillers for them.

    fax_cover     fictional hospital fax cover sheet (D24 page 1)
    consult_note  fictional clinic consultation note (D25)

Both organizations are fictional. make_blank() writes the empty form (for handwriting); fill() writes a
typed placeholder at the same positions, used until a handwritten photo replaces it.
"""

import os
import textwrap

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

STAMP = ""  # v1.0 renders carried "FICTIONAL TEST DATA - OFMATBench"; removed for the hard split (Nov 26)
W, H = letter

# field name -> (label, x, y, line length). Values are written just above the line at (x + label width, y).
LAYOUTS = {
    "fax_cover": {
        "header": [
            "ST. BRIGID HOSPITAL",
            "Diagnostic Imaging  |  1 Brigid Way, Hamilton ON  |  Fax 905-555-0300",
            "FAX COVER SHEET",
        ],
        "fields": [
            ("date", "Date:", 60, 640, 200),
            ("pages", "Pages:", 330, 640, 170),
            ("to", "To:", 60, 600, 440),
            ("to_clinic", "Clinic:", 60, 565, 440),
            ("to_fax", "Fax:", 60, 530, 200),
            ("from", "From:", 60, 495, 440),
            ("from_fax", "Fax:", 60, 460, 200),
            ("re", "Re:", 60, 425, 440),
        ],
        "box": ("message", "Message:", 60, 390, 300, 6),
        "footer": "CONFIDENTIAL: intended only for the named recipient. If received in error, notify the sender "
        "and destroy all copies.",
    },
    "consult_note": {
        "header": [
            "LAKESHORE GERIATRIC CLINIC",
            "450 Lakeshore Rd, Burlington ON  |  Tel 905-555-0410  |  Fax 905-555-0411",
            "CONSULTATION NOTE",
        ],
        "fields": [
            ("date", "Date:", 60, 640, 200),
            ("to", "To:", 60, 605, 440),
            ("patient", "Patient:", 60, 570, 440),
            ("dob", "Date of birth:", 60, 535, 200),
            ("health_card", "Health card:", 300, 535, 200),
            ("reason", "Reason:", 60, 500, 440),
        ],
        "box": ("note", "Assessment / plan:", 60, 465, 330, 11),
        "signature": ("signature", "Signature:", 60, 110, 250),
        "footer": "",
    },
}


def _page(c, kind, values=None, typed=True):
    L = LAYOUTS[kind]
    c.setFont("Helvetica-Bold", 15)
    c.drawCentredString(W / 2, 740, L["header"][0])
    c.setFont("Helvetica", 9.5)
    c.drawCentredString(W / 2, 724, L["header"][1])
    c.setFont("Helvetica-Bold", 13)
    c.drawCentredString(W / 2, 692, L["header"][2])
    c.line(60, 680, W - 60, 680)
    font = ("Courier", 11)
    for name, label, x, y, ln in L["fields"]:
        c.setFont("Helvetica", 10.5)
        c.drawString(x, y, label)
        lw = c.stringWidth(label, "Helvetica", 10.5) + 6
        c.line(x + lw, y - 2, x + lw + ln - lw if ln > lw else x + ln, y - 2)
        c.line(x + lw, y - 2, x + ln, y - 2)
        if values and values.get(name):
            c.setFont(*font)
            c.drawString(x + lw + 2, y + 1, str(values[name]))
    name, label, x, y, height, nlines = L["box"]
    c.setFont("Helvetica", 10.5)
    c.drawString(x, y, label)
    gap = height / nlines
    for k in range(1, nlines + 1):
        c.line(x, y - k * gap, W - 60, y - k * gap)
    if values and values.get(name):
        c.setFont(*font)
        for k, part in enumerate(textwrap.wrap(str(values[name]), 70)[:nlines]):
            c.drawString(x + 2, y - (k + 1) * gap + 3, part)
    if "signature" in L:
        n, label, sx, sy, ln = L["signature"]
        c.setFont("Helvetica", 10.5)
        c.drawString(sx, sy, label)
        c.line(sx + 60, sy - 2, sx + ln, sy - 2)
        if values and values.get(n):
            c.setFont("Times-Italic", 13)
            c.drawString(sx + 64, sy + 1, values[n])
    if L.get("footer"):
        c.setFont("Helvetica-Oblique", 8)
        for k, part in enumerate(textwrap.wrap(L["footer"], 110)):
            c.drawString(60, 70 - 11 * k, part)
    c.setFont("Helvetica", 6)
    c.drawCentredString(W / 2 + 60, 8, STAMP)


def make_blank(kind, out_pdf):
    os.makedirs(os.path.dirname(out_pdf) or ".", exist_ok=True)
    c = canvas.Canvas(out_pdf, pagesize=letter)
    _page(c, kind)
    c.save()
    return out_pdf


def fill(kind, data, out_pdf):
    os.makedirs(os.path.dirname(out_pdf) or ".", exist_ok=True)
    c = canvas.Canvas(out_pdf, pagesize=letter)
    _page(c, kind, data)
    c.save()
    return out_pdf


def as_text(kind, data):
    L = LAYOUTS[kind]
    lines = [L["header"][0], L["header"][1], L["header"][2]]
    for name, label, *_ in L["fields"]:
        lines.append(f"{label} {data.get(name, '')}")
    lines.append(f"{L['box'][1]} {data.get(L['box'][0], '')}")
    if "signature" in L:
        lines.append(f"Signature: [signed] {data.get('signature', '')}")
    return "\n".join(lines)
