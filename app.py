"""Streamlit UI for file2md — convert anything to Markdown."""

from __future__ import annotations

import io
import os
import tempfile
from pathlib import Path

import streamlit as st

# ---------------------------------------------------------------------------
# Page config (must be first Streamlit call)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="file2md · Convert anything to Markdown",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Custom CSS
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
    /* Gradient header */
    .hero {
        background: linear-gradient(135deg, #6C63FF 0%, #3EC6E0 100%);
        border-radius: 12px;
        padding: 2rem 2.5rem;
        margin-bottom: 1.5rem;
    }
    .hero h1 { color: #fff; margin: 0; font-size: 2.2rem; }
    .hero p  { color: rgba(255,255,255,0.85); margin: 0.4rem 0 0; font-size: 1.05rem; }

    /* Badge pills */
    .badge {
        display: inline-block;
        background: rgba(108,99,255,0.18);
        border: 1px solid rgba(108,99,255,0.5);
        color: #a89fff;
        border-radius: 999px;
        padding: 2px 10px;
        font-size: 0.78rem;
        margin: 2px;
    }

    /* Result box */
    .result-box {
        background: #1C1E26;
        border: 1px solid #2e3140;
        border-radius: 10px;
        padding: 1.2rem 1.5rem;
    }

    /* Sidebar section label */
    .sidebar-label {
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #6C63FF;
        font-weight: 700;
        margin: 1rem 0 0.3rem;
    }

    div[data-testid="stTabs"] button { font-size: 1rem; }

    /* Hide Streamlit's default footer */
    footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
ACCEPT_TYPES = [
    "docx", "pptx", "xlsx", "csv",
    "pdf",
    "html", "htm",
    "png", "jpg", "jpeg", "gif", "webp", "bmp", "tiff",
    "mp3", "mp4", "m4a", "wav", "webm", "ogg", "flac",
    "zip",
    "txt", "md",
]

TYPE_BADGES = {
    "Office":   ["docx", "pptx", "xlsx", "csv"],
    "PDF":      ["pdf"],
    "Web":      ["html", "htm"],
    "Image":    ["png", "jpg", "jpeg", "gif", "webp", "bmp", "tiff"],
    "Audio":    ["mp3", "mp4", "m4a", "wav", "webm", "ogg", "flac"],
    "Archive":  ["zip"],
    "Text":     ["txt", "md"],
}

# ---------------------------------------------------------------------------
# Hero
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero">
      <h1>📄 file2md</h1>
      <p>Convert files &amp; YouTube links to clean Markdown — ready for AI ingestion.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Supported-type badges
badge_html = ""
for group, exts in TYPE_BADGES.items():
    badge_html += f"<span class='badge'>✦ {group}</span> "
st.markdown(badge_html + "<span class='badge'>▶ YouTube</span>", unsafe_allow_html=True)
st.markdown("")

# ---------------------------------------------------------------------------
# Sidebar — settings
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## ⚙️ Settings")

    st.markdown("<p class='sidebar-label'>OpenAI API Key</p>", unsafe_allow_html=True)
    api_key_input = st.text_input(
        "OpenAI API Key",
        type="password",
        placeholder="sk-…  (for AI image & audio)",
        label_visibility="collapsed",
    )
    # Prefer explicit input over env var
    openai_api_key = api_key_input or os.environ.get("OPENAI_API_KEY", "")

    st.markdown("<p class='sidebar-label'>Image Options</p>", unsafe_allow_html=True)
    use_ai  = st.toggle("AI description (GPT-4o)", value=True)
    use_ocr = st.toggle("OCR text extraction",     value=True)

    vision_model = st.selectbox(
        "Vision model",
        ["gpt-4o", "gpt-4o-mini"],
        help="Model used for image descriptions.",
    )

    st.markdown("<p class='sidebar-label'>Audio Options</p>", unsafe_allow_html=True)
    whisper_model = st.selectbox(
        "Whisper model",
        ["whisper-1"],
        help="Model used for audio transcription.",
    )

    st.markdown("<p class='sidebar-label'>PDF Options</p>", unsafe_allow_html=True)
    ocr_fallback = st.toggle("OCR fallback for scanned PDFs", value=True)

    st.markdown("---")
    st.markdown(
        "[![GitHub](https://img.shields.io/badge/View%20on-GitHub-181717?logo=github)](https://github.com)",
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Helper: build OpenAI client only when needed
# ---------------------------------------------------------------------------
@st.cache_resource(show_spinner=False)
def _get_openai_client(key: str):
    import openai
    return openai.OpenAI(api_key=key)


def get_client():
    if not openai_api_key:
        return None
    return _get_openai_client(openai_api_key)


# ---------------------------------------------------------------------------
# Tabs: File upload | YouTube URL | Paste HTML
# ---------------------------------------------------------------------------
tab_file, tab_yt, tab_html = st.tabs(["📁 Upload File", "▶ YouTube URL", "🌐 Paste HTML"])

result_md: str | None = None
source_label: str = ""

# ── Tab 1: File upload ────────────────────────────────────────────────────
with tab_file:
    uploaded = st.file_uploader(
        "Drop a file or click to browse",
        type=ACCEPT_TYPES,
        label_visibility="collapsed",
    )
    convert_file_btn = st.button("Convert File", type="primary", use_container_width=True)

    if convert_file_btn and uploaded:
        suffix = Path(uploaded.name).suffix
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            tmp.write(uploaded.read())
            tmp_path = Path(tmp.name)

        with st.spinner(f"Converting **{uploaded.name}** …"):
            try:
                from file2md.core import convert_file as _convert_file

                kwargs: dict = {
                    "use_ai":  use_ai,
                    "use_ocr": use_ocr,
                    "model":   vision_model,
                    "ocr_fallback": ocr_fallback,
                }
                if use_ai or suffix.lower() in {".mp3", ".mp4", ".m4a", ".wav", ".webm", ".ogg", ".flac"}:
                    client = get_client()
                    if client:
                        kwargs["openai_client"] = client

                result_md = _convert_file(tmp_path, **kwargs)
                source_label = uploaded.name
            except Exception as exc:
                st.error(f"**Conversion failed:** {exc}")
            finally:
                tmp_path.unlink(missing_ok=True)
    elif convert_file_btn:
        st.warning("Please upload a file first.")

# ── Tab 2: YouTube URL ────────────────────────────────────────────────────
with tab_yt:
    yt_url = st.text_input(
        "YouTube URL",
        placeholder="https://www.youtube.com/watch?v=…",
        label_visibility="collapsed",
    )
    convert_yt_btn = st.button("Fetch Transcript", type="primary", use_container_width=True)

    if convert_yt_btn and yt_url:
        with st.spinner("Fetching transcript …"):
            try:
                from file2md.converters.youtube import youtube_to_md
                result_md = youtube_to_md(yt_url)
                source_label = yt_url
            except Exception as exc:
                st.error(f"**Failed:** {exc}")
    elif convert_yt_btn:
        st.warning("Please enter a YouTube URL.")

# ── Tab 3: Paste HTML ─────────────────────────────────────────────────────
with tab_html:
    html_input = st.text_area(
        "Paste HTML",
        height=220,
        placeholder="<html>…</html>",
        label_visibility="collapsed",
    )
    convert_html_btn = st.button("Convert HTML", type="primary", use_container_width=True)

    if convert_html_btn and html_input:
        with st.spinner("Converting HTML …"):
            try:
                from file2md.converters.html import html_string_to_md
                result_md = html_string_to_md(html_input)
                source_label = "pasted HTML"
            except Exception as exc:
                st.error(f"**Failed:** {exc}")
    elif convert_html_btn:
        st.warning("Please paste some HTML first.")

# ---------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------
if result_md is not None:
    st.markdown("---")

    col_left, col_right = st.columns([1, 1], gap="large")

    # ── Left: rendered preview ──────────────────────────────────────────
    with col_left:
        st.markdown("### 👁️ Preview")
        with st.container(border=True):
            st.markdown(result_md)

    # ── Right: raw Markdown ─────────────────────────────────────────────
    with col_right:
        st.markdown("### 📋 Raw Markdown")

        char_count = len(result_md)
        word_count = len(result_md.split())
        line_count = result_md.count("\n") + 1
        st.caption(f"{char_count:,} chars · {word_count:,} words · {line_count:,} lines")

        st.code(result_md, language="markdown")

        # Download button
        filename = (
            Path(source_label).stem + ".md"
            if "." in source_label
            else "output.md"
        )
        st.download_button(
            label="⬇️ Download Markdown",
            data=result_md.encode("utf-8"),
            file_name=filename,
            mime="text/markdown",
            use_container_width=True,
        )

        # Copy-friendly expander
        with st.expander("📌 Copy to clipboard"):
            st.text_area(
                "Select all and copy",
                value=result_md,
                height=300,
                label_visibility="collapsed",
            )
