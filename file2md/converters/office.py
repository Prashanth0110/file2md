"""Word (.docx), PowerPoint (.pptx), and Excel (.xlsx/.csv) → Markdown."""

from __future__ import annotations

import csv
import io
from pathlib import Path


# ---------------------------------------------------------------------------
# Word
# ---------------------------------------------------------------------------

def docx_to_md(path: Path) -> str:
    try:
        from docx import Document
        from docx.oxml.ns import qn
    except ImportError:
        raise ImportError("python-docx is required: pip install python-docx")

    doc = Document(str(path))
    lines: list[str] = []

    for para in doc.paragraphs:
        style = para.style.name or ""
        text = para.text.strip()
        if not text:
            lines.append("")
            continue

        if style.startswith("Heading"):
            try:
                level = int(style.split()[-1])
            except ValueError:
                level = 1
            level = max(1, min(level, 6))
            lines.append(f"{'#' * level} {text}")
        elif style == "List Bullet":
            lines.append(f"- {text}")
        elif style == "List Number":
            lines.append(f"1. {text}")
        else:
            lines.append(text)

    # Tables
    for table in doc.tables:
        rows = [[cell.text.strip() for cell in row.cells] for row in table.rows]
        if not rows:
            continue
        header = rows[0]
        lines.append("")
        lines.append("| " + " | ".join(header) + " |")
        lines.append("| " + " | ".join("---" for _ in header) + " |")
        for row in rows[1:]:
            lines.append("| " + " | ".join(row) + " |")
        lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# PowerPoint
# ---------------------------------------------------------------------------

def pptx_to_md(path: Path) -> str:
    try:
        from pptx import Presentation
        from pptx.util import Pt
    except ImportError:
        raise ImportError("python-pptx is required: pip install python-pptx")

    prs = Presentation(str(path))
    sections: list[str] = []

    for slide_num, slide in enumerate(prs.slides, 1):
        slide_lines: list[str] = [f"## Slide {slide_num}"]

        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            for para in shape.text_frame.paragraphs:
                text = para.text.strip()
                if not text:
                    continue
                # Use font size to guess title vs body
                runs = [r for r in para.runs if r.font.size]
                max_size = max((r.font.size for r in runs), default=0)
                if max_size and max_size >= 2400000:  # ~24pt in EMUs
                    slide_lines.append(f"### {text}")
                else:
                    slide_lines.append(f"- {text}")

        sections.append("\n".join(slide_lines))

    return "\n\n---\n\n".join(sections)


# ---------------------------------------------------------------------------
# Excel / CSV
# ---------------------------------------------------------------------------

def xlsx_to_md(path: Path) -> str:
    try:
        import openpyxl
    except ImportError:
        raise ImportError("openpyxl is required: pip install openpyxl")

    wb = openpyxl.load_workbook(str(path), data_only=True)
    parts: list[str] = []

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            continue

        parts.append(f"## Sheet: {sheet_name}\n")
        # Find max column count ignoring trailing Nones
        col_count = max(
            sum(1 for c in row if c is not None) for row in rows
        )
        if col_count == 0:
            continue

        header = [str(c) if c is not None else "" for c in rows[0][:col_count]]
        parts.append("| " + " | ".join(header) + " |")
        parts.append("| " + " | ".join("---" for _ in header) + " |")
        for row in rows[1:]:
            cells = [str(c) if c is not None else "" for c in row[:col_count]]
            # Pad if row is shorter
            while len(cells) < col_count:
                cells.append("")
            parts.append("| " + " | ".join(cells) + " |")
        parts.append("")

    return "\n".join(parts)


def csv_to_md(path: Path) -> str:
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        rows = list(reader)

    if not rows:
        return ""

    header = rows[0]
    lines = [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join("---" for _ in header) + " |",
    ]
    for row in rows[1:]:
        while len(row) < len(header):
            row.append("")
        lines.append("| " + " | ".join(row) + " |")

    return "\n".join(lines)
