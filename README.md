# file2md

Convert almost any file — or a YouTube URL — to clean Markdown, ready for AI ingestion.

## Supported inputs

| Type | Extensions |
|---|---|
| Word | `.docx` |
| PowerPoint | `.pptx` |
| Excel / CSV | `.xlsx`, `.csv` |
| PDF | `.pdf` (with OCR fallback for scanned pages) |
| HTML | `.html`, `.htm` |
| Images | `.png`, `.jpg`, `.gif`, `.webp`, `.bmp`, `.tiff` |
| Audio | `.mp3`, `.mp4`, `.m4a`, `.wav`, `.webm`, `.ogg`, `.flac` |
| YouTube | Any `youtube.com` or `youtu.be` URL |
| ZIP archive | `.zip` (each file inside is converted recursively) |
| Plain text | `.txt`, `.md` (passed through) |

## Install

```bash
# Minimal (HTML only)
pip install -e .

# Everything
pip install -e ".[all]"

# Pick what you need
pip install -e ".[office,pdf,ocr,ai,youtube]"
```

> **OCR** also requires [Tesseract](https://github.com/tesseract-ocr/tesseract) installed on your system.

## CLI

```bash
# Convert a file, print to stdout
convert report.pdf

# Save to a file
convert deck.pptx -o deck.md

# YouTube transcript
convert "https://www.youtube.com/watch?v=dQw4w9WgXcQ" -o transcript.md

# Skip AI image descriptions
convert diagram.png --no-ai

# Skip OCR
convert scan.pdf --no-ocr
```

### All CLI options

```
convert <source> [-o FILE] [--no-ai] [--no-ocr] [--model MODEL] [--whisper-model MODEL]
```

## Library

```python
from file2md import convert

# Any file
md = convert("report.pdf")
md = convert("archive.zip")

# YouTube
md = convert("https://youtu.be/dQw4w9WgXcQ")

# Control AI/OCR behaviour
md = convert("diagram.png", use_ai=True, use_ocr=True, model="gpt-4o")

# Bring your own OpenAI client (useful for custom base_url, org, etc.)
import openai
client = openai.OpenAI(api_key="sk-...")
md = convert("photo.jpg", openai_client=client)

# Convert from within a loop
from pathlib import Path
results = {p: convert(p) for p in Path("docs/").glob("**/*") if p.is_file()}
```

## Environment variables

| Variable | Purpose |
|---|---|
| `OPENAI_API_KEY` | Required for image AI descriptions and audio transcription |

## How it works

```
source
  ├─ YouTube URL  ──────────────────► youtube_transcript_api
  └─ local file
       ├─ .docx/.pptx/.xlsx/.csv ──► python-docx / python-pptx / openpyxl
       ├─ .pdf ──────────────────── ► pdfplumber  (+pytesseract OCR fallback)
       ├─ .html/.htm ─────────────► html2text + BeautifulSoup
       ├─ image ──────────────────► pytesseract OCR  +  GPT-4o vision
       ├─ audio ──────────────────► OpenAI Whisper API
       ├─ .zip  ──────────────────► extract → convert each member recursively
       └─ .txt/.md ───────────────► passthrough
```
