"""Image → Markdown via OCR and/or GPT-4o vision description."""

from __future__ import annotations

import base64
from pathlib import Path


def image_to_md(
    path: Path,
    *,
    use_ai: bool = True,
    use_ocr: bool = True,
    ai_prompt: str = "Describe this image in detail. If it contains text, transcribe it exactly.",
    openai_client=None,
    model: str = "gpt-4o",
) -> str:
    parts: list[str] = [f"## Image: {path.name}\n"]

    if use_ocr:
        ocr_text = _run_ocr(path)
        if ocr_text.strip():
            parts.append("### Extracted Text (OCR)\n")
            parts.append(ocr_text.strip())

    if use_ai:
        description = _run_vision(path, ai_prompt, openai_client, model)
        parts.append("\n### AI Description\n")
        parts.append(description.strip())

    return "\n".join(parts)


def _run_ocr(path: Path) -> str:
    try:
        import pytesseract
        from PIL import Image
    except ImportError:
        return "<!-- OCR skipped: install pytesseract and Pillow -->"

    try:
        img = Image.open(str(path))
        return pytesseract.image_to_string(img)
    except Exception as exc:
        return f"<!-- OCR failed: {exc} -->"


def _run_vision(path: Path, prompt: str, client, model: str) -> str:
    if client is None:
        try:
            import openai
            client = openai.OpenAI()
        except ImportError:
            return "<!-- AI description skipped: install openai -->"

    try:
        data = base64.b64encode(path.read_bytes()).decode()
        suffix = path.suffix.lower().lstrip(".")
        mime_map = {"jpg": "jpeg", "jpeg": "jpeg", "png": "png", "gif": "gif", "webp": "webp"}
        mime = f"image/{mime_map.get(suffix, 'jpeg')}"

        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{data}"}},
                        {"type": "text", "text": prompt},
                    ],
                }
            ],
            max_tokens=1024,
        )
        return response.choices[0].message.content or ""
    except Exception as exc:
        return f"<!-- AI description failed: {exc} -->"
