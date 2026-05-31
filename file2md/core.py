"""Central dispatcher: route a file path or YouTube URL to the right converter."""

from __future__ import annotations

from pathlib import Path
from typing import Any


# Extension → converter function name
_EXT_MAP: dict[str, str] = {
    # Office
    ".docx": "docx",
    ".pptx": "pptx",
    ".xlsx": "xlsx",
    ".csv": "csv",
    # PDF
    ".pdf": "pdf",
    # Web
    ".html": "html",
    ".htm": "html",
    # Images
    ".png": "image",
    ".jpg": "image",
    ".jpeg": "image",
    ".gif": "image",
    ".webp": "image",
    ".bmp": "image",
    ".tiff": "image",
    ".tif": "image",
    # Audio
    ".mp3": "audio",
    ".mp4": "audio",
    ".m4a": "audio",
    ".wav": "audio",
    ".webm": "audio",
    ".ogg": "audio",
    ".flac": "audio",
    ".mpeg": "audio",
    ".mpga": "audio",
    # Archive
    ".zip": "zip",
    # Plain text — pass through with light wrapping
    ".md": "passthrough",
    ".txt": "passthrough",
}


def convert_file(path: Path | str, **kwargs: Any) -> str:
    """Convert a local file to Markdown.

    Extra *kwargs* are forwarded to the individual converter so callers can pass
    things like ``use_ai=False``, ``openai_client=...``, etc.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    ext = path.suffix.lower()
    converter_key = _EXT_MAP.get(ext)

    if converter_key is None:
        # Fall back to plain-text passthrough for unknown extensions
        converter_key = "passthrough"

    return _dispatch(converter_key, path, **kwargs)


def convert(source: str | Path, **kwargs: Any) -> str:
    """Convert a file path *or* a YouTube URL to Markdown.

    This is the main public entry point for library use.
    """
    s = str(source)
    if _is_youtube(s):
        from file2md.converters.youtube import youtube_to_md
        return youtube_to_md(s)

    return convert_file(source, **kwargs)


# ---------------------------------------------------------------------------
# Internal dispatch
# ---------------------------------------------------------------------------

def _dispatch(key: str, path: Path, **kwargs) -> str:
    if key == "docx":
        from file2md.converters.office import docx_to_md
        return docx_to_md(path)

    if key == "pptx":
        from file2md.converters.office import pptx_to_md
        return pptx_to_md(path)

    if key == "xlsx":
        from file2md.converters.office import xlsx_to_md
        return xlsx_to_md(path)

    if key == "csv":
        from file2md.converters.office import csv_to_md
        return csv_to_md(path)

    if key == "pdf":
        ocr = kwargs.pop("ocr_fallback", True)
        from file2md.converters.pdf import pdf_to_md
        return pdf_to_md(path, ocr_fallback=ocr)

    if key == "html":
        from file2md.converters.html import html_to_md
        return html_to_md(path)

    if key == "image":
        from file2md.converters.image import image_to_md
        return image_to_md(path, **kwargs)

    if key == "audio":
        from file2md.converters.audio import audio_to_md
        return audio_to_md(path, **kwargs)

    if key == "zip":
        from file2md.converters.archive import zip_to_md
        return zip_to_md(path, **kwargs)

    if key == "passthrough":
        text = path.read_text(encoding="utf-8", errors="replace")
        if path.suffix.lower() == ".md":
            return text
        return f"```\n{text}\n```"

    raise ValueError(f"Unknown converter key: {key}")


def _is_youtube(s: str) -> bool:
    return "youtube.com" in s or "youtu.be" in s
