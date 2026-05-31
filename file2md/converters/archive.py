"""ZIP archive → Markdown by converting each contained file."""

from __future__ import annotations

import tempfile
import zipfile
from pathlib import Path


def zip_to_md(path: Path, **convert_kwargs) -> str:
    # Import here to avoid circular import — core is the dispatcher
    from file2md.core import convert_file

    parts: list[str] = [f"# Archive: {path.name}\n"]

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        with zipfile.ZipFile(str(path)) as zf:
            members = [m for m in zf.namelist() if not m.endswith("/")]
            zf.extractall(tmp)

        for member in sorted(members):
            member_path = tmp_path / member
            parts.append(f"\n---\n\n## File: `{member}`\n")
            try:
                md = convert_file(member_path, **convert_kwargs)
                parts.append(md)
            except Exception as exc:
                parts.append(f"<!-- Could not convert `{member}`: {exc} -->")

    return "\n".join(parts)
