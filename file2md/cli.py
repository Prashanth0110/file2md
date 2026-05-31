"""CLI entry point: `convert <source> [options]`"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from file2md.core import convert


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="convert",
        description="Convert files or YouTube URLs to clean Markdown.",
    )
    parser.add_argument(
        "source",
        help="File path or YouTube URL to convert.",
    )
    parser.add_argument(
        "-o", "--output",
        metavar="FILE",
        help="Write Markdown to FILE instead of stdout.",
    )
    parser.add_argument(
        "--no-ai",
        action="store_true",
        help="Disable AI (GPT-4o) image descriptions.",
    )
    parser.add_argument(
        "--no-ocr",
        action="store_true",
        help="Disable OCR text extraction from images.",
    )
    parser.add_argument(
        "--model",
        default="gpt-4o",
        metavar="MODEL",
        help="OpenAI model to use for image descriptions (default: gpt-4o).",
    )
    parser.add_argument(
        "--whisper-model",
        default="whisper-1",
        metavar="MODEL",
        dest="whisper_model",
        help="Whisper model for audio transcription (default: whisper-1).",
    )

    args = parser.parse_args(argv)

    kwargs: dict = {}
    if args.no_ai:
        kwargs["use_ai"] = False
    if args.no_ocr:
        kwargs["use_ocr"] = False
    if args.model != "gpt-4o":
        kwargs["model"] = args.model
    if args.whisper_model != "whisper-1":
        kwargs["model"] = args.whisper_model  # audio converter also uses `model`

    try:
        result = convert(args.source, **kwargs)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
    except ImportError as exc:
        print(f"Missing dependency: {exc}", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:
        print(f"Conversion failed: {exc}", file=sys.stderr)
        sys.exit(1)

    if args.output:
        out = Path(args.output)
        out.write_text(result, encoding="utf-8")
        print(f"Written to {out}")
    else:
        print(result)


if __name__ == "__main__":
    main()
