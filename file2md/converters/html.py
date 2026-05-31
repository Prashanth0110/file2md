"""HTML (file or URL string) → Markdown."""

from __future__ import annotations

from pathlib import Path


def html_to_md(path: Path) -> str:
    try:
        import html2text
        from bs4 import BeautifulSoup
    except ImportError:
        raise ImportError(
            "beautifulsoup4 and html2text are required: "
            "pip install beautifulsoup4 html2text"
        )

    raw = path.read_text(encoding="utf-8", errors="replace")
    soup = BeautifulSoup(raw, "html.parser")

    # Strip noise
    for tag in soup(["script", "style", "noscript", "nav", "footer", "aside"]):
        tag.decompose()

    converter = html2text.HTML2Text()
    converter.ignore_links = False
    converter.ignore_images = False
    converter.body_width = 0  # don't hard-wrap
    converter.unicode_snob = True

    return converter.handle(str(soup)).strip()


def html_string_to_md(html: str) -> str:
    """Convert an HTML string (not a file) to Markdown."""
    try:
        import html2text
        from bs4 import BeautifulSoup
    except ImportError:
        raise ImportError(
            "beautifulsoup4 and html2text are required: "
            "pip install beautifulsoup4 html2text"
        )

    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    converter = html2text.HTML2Text()
    converter.ignore_links = False
    converter.body_width = 0
    converter.unicode_snob = True

    return converter.handle(str(soup)).strip()
