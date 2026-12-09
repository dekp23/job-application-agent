#!/usr/bin/env python3
"""Build a one-page cover letter PDF from a small JSON spec.

Usage:
    python cover_letter.py spec.json            # or: cat spec.json | python cover_letter.py -
    python cover_letter.py spec.json --out "Cover Letter - Name - Company - Role.pdf"

Spec (only "paragraphs" and "company" are required; the rest come from defaults or the profile):
{
  "name": "Pat Q. Doe",
  "contact": "Providence, RI · me@example.com · (401) 555-0100 · github.com/me",
  "date": "December 9, 2026",              # default: today
  "recipient": ["PTC Talent Acquisition", "121 Seaport Boulevard, Boston, MA 02210"],
  "salutation": "Dear PTC Hiring Team,",     # default: "Dear <company> Hiring Team,"
  "company": "PTC",
  "role": "Onshape Software Engineer Intern",
  "paragraphs": ["...", "..."],
  "signoff": ["Sincerely,", "Pat Doe"], # default uses name without middle initial
  "out": "/path/to/output.pdf"               # default: ./Cover Letter - <name> - <company> - <role>.pdf
}

Paragraphs may share text: put reusable sentences in "snippets": {"intro": "..."} and write
"{intro}" inside a paragraph. Prints: output path, word count, page count. Warns if the letter
runs past one page or 350 words, so the caller can trim words rather than shrink the type.
Requires reportlab (pip install reportlab).
"""
import argparse
import datetime as dt
import json
import re
import sys
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


def safe_filename(s):
    # Keep letters, digits, spaces and . _ - so desktop apps don't mangle the name.
    return re.sub(r"\s+", " ", re.sub(r"[^\w .\-]", "", s, flags=re.UNICODE)).strip()


def load_spec(path):
    raw = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
    return json.loads(raw)


def build(spec, out=None):
    snippets = spec.get("snippets", {})
    paras = [p.format(**snippets) if snippets else p for p in spec["paragraphs"]]
    name = spec.get("name", "")
    company = spec["company"]
    role = spec.get("role", "")
    first_last = re.sub(r"\s+[A-Z]\.\s+", " ", name) if name else ""
    date = spec.get("date") or dt.date.today().strftime("%B %-d, %Y")
    salutation = spec.get("salutation") or f"Dear {company} Hiring Team,"
    signoff = spec.get("signoff") or ["Sincerely,", first_last or name]
    out = out or spec.get("out") or safe_filename(f"Cover Letter - {first_last} - {company} - {role}".rstrip(" -")) + ".pdf"

    body = ParagraphStyle("b", fontName="Helvetica", fontSize=11, leading=15)
    doc = SimpleDocTemplate(out, pagesize=letter, leftMargin=inch, rightMargin=inch,
                            topMargin=0.9 * inch, bottomMargin=0.9 * inch,
                            title=f"Cover Letter - {first_last}", author=first_last)
    story = []
    if name:
        story.append(Paragraph(f"<b>{escape(name)}</b>", body))
    if spec.get("contact"):
        story.append(Paragraph(escape(spec["contact"]), body))
    story += [Spacer(1, 6), Paragraph(escape(date), body), Spacer(1, 6)]
    for line in spec.get("recipient", []):
        story.append(Paragraph(escape(line), body))
    story += [Spacer(1, 6), Paragraph(escape(salutation), body), Spacer(1, 8)]
    for p in paras:
        story += [Paragraph(escape(p), body), Spacer(1, 9)]
    for line in signoff:
        story.append(Paragraph(escape(line), body))

    pages = {"n": 0}

    def count(canvas, _doc):
        pages["n"] = canvas.getPageNumber()

    doc.build(story, onFirstPage=count, onLaterPages=count)
    words = sum(len(p.split()) for p in paras)
    print(json.dumps({"out": out, "words": words, "pages": pages["n"]}))
    if pages["n"] > 1 or words > 350:
        print("WARNING: over one page or 350 words - cut words, don't shrink the font.", file=sys.stderr)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("spec", help="JSON spec file, or - for stdin")
    ap.add_argument("--out", help="output PDF path (overrides spec.out)")
    a = ap.parse_args()
    build(load_spec(a.spec), a.out)


if __name__ == "__main__":
    main()
