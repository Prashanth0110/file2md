"""PDF → Markdown, with optional OCR fallback for scanned pages."""

from __future__ import annotations

from pathlib import Path


def pdf_to_md(path: Path, ocr_fallback: bool = True) -> str:
    try:
        import pdfplumber
    except ImportError:
        raise ImportError("pdfplumber is required: pip install pdfplumber")

    pages: list[str] = []

    with pdfplumber.open(str(path)) as pdf:
        for page_num, page in enumerate(pdf.pages, 1):
            text = page.extract_text() or ""

            # If page has no selectable text, attempt OCR
            if not text.strip() and ocr_fallback:
                text = _ocr_page(page, page_num)

            # Extract tables
            table_md = _extract_tables(page)

            page_content = f"<!-- Page {page_num} -->\n"
            if text.strip():
                page_content += text.strip() + "\n"
            if table_md:
                page_content += "\n" + table_md + "\n"

            pages.append(page_content)

    return "\n\n---\n\n".join(pages)


def _ocr_page(page, page_num: int) -> str:
    try:
        import pytesseract
        from PIL import Image
    except ImportError:
        return f"<!-- OCR skipped for page {page_num}: install pytesseract and Pillow -->"

    try:
        img = page.to_image(resolution=200).original
        return pytesseract.image_to_string(img)
    except Exception as exc:
        return f"<!-- OCR failed for page {page_num}: {exc} -->"


def _extract_tables(page) -> str:
    lines: list[str] = []
    for table in page.extract_tables():
        if not table:
            continue
        header = [str(c or "") for c in table[0]]
        lines.append("| " + " | ".join(header) + " |")
        lines.append("| " + " | ".join("---" for _ in header) + " |")
        for row in table[1:]:
            cells = [str(c or "") for c in row]
            while len(cells) < len(header):
                cells.append("")
            lines.append("| " + " | ".join(cells) + " |")
        lines.append("")
    return "\n".join(lines)
