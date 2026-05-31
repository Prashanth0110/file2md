"""YouTube URL → Markdown transcript."""

from __future__ import annotations

import re


_YT_PATTERNS = [
    r"(?:v=|youtu\.be/|embed/|shorts/)([A-Za-z0-9_-]{11})",
]


def youtube_to_md(url: str) -> str:
    video_id = _extract_id(url)
    if not video_id:
        raise ValueError(f"Could not extract YouTube video ID from: {url}")

    try:
        from youtube_transcript_api import YouTubeTranscriptApi, NoTranscriptFound, TranscriptsDisabled
    except ImportError:
        raise ImportError(
            "youtube-transcript-api is required: pip install youtube-transcript-api"
        )

    try:
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
        # Prefer manually created, fall back to auto-generated
        try:
            transcript = transcript_list.find_manually_created_transcript(["en"])
        except Exception:
            transcript = transcript_list.find_generated_transcript(["en"])

        entries = transcript.fetch()
    except (NoTranscriptFound, TranscriptsDisabled) as exc:
        return f"<!-- No transcript available for {url}: {exc} -->"
    except Exception as exc:
        return f"<!-- Failed to fetch transcript for {url}: {exc} -->"

    lines = [f"## YouTube Transcript", f"**URL:** {url}\n"]

    # Group entries into paragraphs by gaps > 3 seconds
    paragraphs: list[list[str]] = []
    current: list[str] = []
    prev_end = 0.0

    for entry in entries:
        start = entry.get("start", 0)
        duration = entry.get("duration", 0)
        text = entry.get("text", "").strip()

        if start - prev_end > 3 and current:
            paragraphs.append(current)
            current = []

        current.append(text)
        prev_end = start + duration

    if current:
        paragraphs.append(current)

    for para in paragraphs:
        lines.append(" ".join(para))
        lines.append("")

    return "\n".join(lines)


def _extract_id(url: str) -> str | None:
    for pattern in _YT_PATTERNS:
        m = re.search(pattern, url)
        if m:
            return m.group(1)
    return None
