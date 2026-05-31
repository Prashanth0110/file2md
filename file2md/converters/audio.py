"""Audio → Markdown transcript via OpenAI Whisper API."""

from __future__ import annotations

from pathlib import Path

SUPPORTED = {".mp3", ".mp4", ".mpeg", ".mpga", ".m4a", ".wav", ".webm", ".ogg", ".flac"}


def audio_to_md(path: Path, *, openai_client=None, model: str = "whisper-1") -> str:
    if path.suffix.lower() not in SUPPORTED:
        raise ValueError(f"Unsupported audio format: {path.suffix}")

    if openai_client is None:
        try:
            import openai
            openai_client = openai.OpenAI()
        except ImportError:
            raise ImportError("openai is required: pip install openai")

    with open(path, "rb") as f:
        response = openai_client.audio.transcriptions.create(
            model=model,
            file=f,
            response_format="text",
        )

    transcript = response if isinstance(response, str) else response.text

    return f"## Transcript: {path.name}\n\n{transcript.strip()}"
