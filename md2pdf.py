#!/usr/bin/env python3
"""Markdown -> PDF (reportlab, DejaVu Unicode). Foydalanish: python3 md2pdf.py <in.md> <out.pdf>"""
import re
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable

SRC, OUT = sys.argv[1], sys.argv[2]
D = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", D + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DV-B", D + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DV-M", D + "DejaVuSansMono.ttf"))

EMOJI = re.compile(
    "[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF←-⇿⬀-⯿️•■-◿✅❌☑]",
    flags=re.UNICODE,
)
LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
BOLD = re.compile(r"\*\*(.+?)\*\*")
CODE = re.compile(r"`([^`]+)`")


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def inline(t):
    t = EMOJI.sub("", t)
    t = esc(t)
    # restore markdown after escaping (links/bold/code use plain chars)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"`([^`]+)`", r'<font face="DV-M" color="#b03060">\1</font>', t)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<font color="#1a5fb4"><u>\1</u></font> (\2)', t)
    return t.strip()


ss = getSampleStyleSheet()
body = ParagraphStyle("body", parent=ss["Normal"], fontName="DV", fontSize=10.5, leading=15, alignment=TA_LEFT)
h1 = ParagraphStyle("h1", fontName="DV-B", fontSize=18, leading=22, spaceBefore=8, spaceAfter=6, textColor=HexColor("#14326e"))
h2 = ParagraphStyle("h2", fontName="DV-B", fontSize=14.5, leading=19, spaceBefore=8, spaceAfter=4, textColor=HexColor("#14326e"))
h3 = ParagraphStyle("h3", fontName="DV-B", fontSize=12.5, leading=16, spaceBefore=6, spaceAfter=3, textColor=HexColor("#222222"))
quote = ParagraphStyle("quote", parent=body, textColor=HexColor("#5a5a5a"), leftIndent=8, fontSize=10)
bullet = ParagraphStyle("bullet", parent=body, leftIndent=14, bulletIndent=4)
mono = ParagraphStyle("mono", parent=body, fontName="DV-M", fontSize=9, textColor=HexColor("#783050"), leftIndent=10)

flow = []
with open(SRC, encoding="utf-8") as f:
    lines = f.read().split("\n")

i, in_code = 0, False
while i < len(lines):
    s = lines[i].rstrip()
    st = s.strip()

    if st.startswith("```"):
        in_code = not in_code
        i += 1
        continue
    if in_code:
        flow.append(Paragraph(inline(s) or "&nbsp;", mono))
        i += 1
        continue

    if st.startswith("|"):
        if re.match(r"^\s*\|[\s:|-]+\|\s*$", s):
            i += 1
            continue
        cells = [c.strip() for c in st.strip("|").split("|")]
        flow.append(Paragraph(" &nbsp;|&nbsp; ".join(inline(c) for c in cells if c), body))
        i += 1
        continue

    if st == "---":
        flow.append(Spacer(1, 3))
        flow.append(HRFlowable(width="100%", thickness=0.5, color=HexColor("#cccccc")))
        flow.append(Spacer(1, 3))
        i += 1
        continue

    m = re.match(r"^(#{1,6})\s+(.*)$", st)
    if m:
        lvl = len(m.group(1))
        flow.append(Paragraph(inline(m.group(2)), h1 if lvl == 1 else h2 if lvl == 2 else h3))
        i += 1
        continue

    if st.startswith(">"):
        flow.append(Paragraph(inline(st.lstrip(">")), quote))
        i += 1
        continue

    mcheck = re.match(r"^- \[[ xX]\]\s+(.*)$", st)
    if mcheck:
        flow.append(Paragraph("[ ] " + inline(mcheck.group(1)), bullet))
        i += 1
        continue

    mnum = re.match(r"^(\d+)\.\s+(.*)$", st)
    if mnum:
        flow.append(Paragraph(f"{mnum.group(1)}. " + inline(mnum.group(2)), bullet))
        i += 1
        continue

    mbul = re.match(r"^[-*]\s+(.*)$", st)
    if mbul:
        flow.append(Paragraph("• " + inline(mbul.group(1)), bullet))
        i += 1
        continue

    if st == "":
        flow.append(Spacer(1, 4))
        i += 1
        continue

    flow.append(Paragraph(inline(st), body))
    i += 1

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm, topMargin=15 * mm, bottomMargin=15 * mm)
doc.build(flow)
print("Saved:", OUT)
