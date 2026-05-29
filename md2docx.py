#!/usr/bin/env python3
"""Конвертер Markdown -> Word (.docx) для обзора по форексу/золоту."""
import re
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

SRC = "docs/forex-gold-trading-obzor.md"
OUT = "docs/forex-gold-trading-obzor.docx"

doc = Document()

# Базовый стиль
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)

LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
BOLD = re.compile(r"\*\*(.+?)\*\*")
CODE = re.compile(r"`([^`]+)`")


def add_runs(paragraph, text):
    """Разбирает inline-разметку: ссылки, **жирный**, `код`."""
    # Сначала вырезаем ссылки, заменяя на маркеры
    pos = 0
    tokens = []
    for m in LINK.finditer(text):
        if m.start() > pos:
            tokens.append(("text", text[pos:m.start()]))
        tokens.append(("link", m.group(1), m.group(2)))
        pos = m.end()
    if pos < len(text):
        tokens.append(("text", text[pos:]))

    for tok in tokens:
        if tok[0] == "link":
            r = paragraph.add_run(tok[1] + " (" + tok[2] + ")")
            r.font.color.rgb = RGBColor(0x1A, 0x5F, 0xB4)
            r.font.underline = True
        else:
            _add_styled(paragraph, tok[1])


def _add_styled(paragraph, text):
    """Жирный и код внутри обычного текста."""
    pos = 0
    # объединяем поиск bold и code последовательно: сначала bold
    parts = []
    for m in BOLD.finditer(text):
        if m.start() > pos:
            parts.append(("n", text[pos:m.start()]))
        parts.append(("b", m.group(1)))
        pos = m.end()
    if pos < len(text):
        parts.append(("n", text[pos:]))

    for kind, chunk in parts:
        # внутри chunk обработаем `код`
        cpos = 0
        sub = []
        for cm in CODE.finditer(chunk):
            if cm.start() > cpos:
                sub.append(("p", chunk[cpos:cm.start()]))
            sub.append(("c", cm.group(1)))
            cpos = cm.end()
        if cpos < len(chunk):
            sub.append(("p", chunk[cpos:]))
        for sk, schunk in sub:
            r = paragraph.add_run(schunk)
            if kind == "b":
                r.bold = True
            if sk == "c":
                r.font.name = "Consolas"
                r.font.color.rgb = RGBColor(0xB0, 0x30, 0x60)


with open(SRC, encoding="utf-8") as f:
    lines = f.read().split("\n")

i = 0
in_code = False
code_buf = []
while i < len(lines):
    line = lines[i]

    # Блоки кода ```
    if line.strip().startswith("```"):
        if not in_code:
            in_code = True
            code_buf = []
        else:
            in_code = False
            p = doc.add_paragraph()
            r = p.add_run("\n".join(code_buf))
            r.font.name = "Consolas"
            r.font.size = Pt(10)
            p.paragraph_format.left_indent = Inches(0.3)
        i += 1
        continue
    if in_code:
        code_buf.append(line)
        i += 1
        continue

    stripped = line.strip()

    # Таблицы
    if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
        header = [c.strip() for c in stripped.strip("|").split("|")]
        rows = []
        j = i + 2
        while j < len(lines) and lines[j].strip().startswith("|"):
            rows.append([c.strip() for c in lines[j].strip().strip("|").split("|")])
            j += 1
        table = doc.add_table(rows=1, cols=len(header))
        table.style = "Light Grid Accent 1"
        for k, h in enumerate(header):
            cell = table.rows[0].cells[k]
            cell.paragraphs[0].clear()
            add_runs(cell.paragraphs[0], h)
            for run in cell.paragraphs[0].runs:
                run.bold = True
        for row in rows:
            cells = table.add_row().cells
            for k, val in enumerate(row):
                if k < len(cells):
                    cells[k].paragraphs[0].clear()
                    add_runs(cells[k].paragraphs[0], val)
        doc.add_paragraph()
        i = j
        continue

    # Горизонтальная линия
    if stripped == "---":
        p = doc.add_paragraph()
        p.add_run("─" * 40).font.color.rgb = RGBColor(0xBB, 0xBB, 0xBB)
        i += 1
        continue

    # Заголовки
    if stripped.startswith("#"):
        m = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        level = len(m.group(1))
        text = m.group(2)
        h = doc.add_heading(level=min(level, 4))
        h.clear()
        add_runs(h, text)
        i += 1
        continue

    # Цитата / дисклеймер
    if stripped.startswith(">"):
        text = stripped.lstrip(">").strip()
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.3)
        add_runs(p, text)
        for r in p.runs:
            r.italic = True
        i += 1
        continue

    # Чекбоксы
    mcheck = re.match(r"^- \[[ xX]\]\s+(.*)$", stripped)
    if mcheck:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run("☐ ")
        add_runs(p, mcheck.group(1))
        i += 1
        continue

    # Нумерованные списки
    mnum = re.match(r"^(\d+)\.\s+(.*)$", stripped)
    if mnum:
        p = doc.add_paragraph(style="List Number")
        add_runs(p, mnum.group(2))
        i += 1
        continue

    # Маркированные списки
    mbul = re.match(r"^[-*]\s+(.*)$", stripped)
    if mbul:
        p = doc.add_paragraph(style="List Bullet")
        add_runs(p, mbul.group(1))
        i += 1
        continue

    # Пустая строка
    if stripped == "":
        i += 1
        continue

    # Обычный абзац
    p = doc.add_paragraph()
    add_runs(p, stripped)
    i += 1

doc.save(OUT)
print("Saved:", OUT)
