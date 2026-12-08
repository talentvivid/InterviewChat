"""Resume attachment + memory.

An uploaded resume is parsed to plain text, stored on disk, and injected into
every subsequent answer prompt so replies are grounded in the candidate's real
projects, roles and achievements. That persistence is the "memory": attach once,
and every later question is answered against it.
"""
from __future__ import annotations

import io
import json
import os
import re
import zipfile
from datetime import datetime, timezone

from . import config

# Cap how much of the resume we feed to the model (keeps prompts affordable).
MAX_CONTEXT_CHARS = 8000

# Reject uploads larger than this (bytes) and cap how much of an inner .docx
# part we are willing to decompress, so a large file or a zip bomb cannot
# exhaust server memory.
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_DOCX_ENTRY_BYTES = 20 * 1024 * 1024

SUPPORTED_EXT = {".pdf", ".docx", ".txt", ".md", ".markdown", ".csv"}


def _decode(data: bytes) -> str:
    for enc in ("utf-8", "utf-16", "cp1252", "latin-1"):
        try:
            return data.decode(enc)
        except (UnicodeDecodeError, LookupError):
            continue
    return data.decode("utf-8", errors="ignore")


def _pdf_text(data: bytes) -> str:
    try:
        from pypdf import PdfReader
    except ImportError as exc:  # pragma: no cover - dependency guard
        raise RuntimeError(
            "PDF support needs pypdf. Run: pip install pypdf"
        ) from exc
    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted:
            raise ValueError(
                "That PDF is password-protected. Please upload an unlocked copy."
            )
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    except ValueError:
        raise
    except Exception as exc:
        # pypdf raises PdfReadError and friends (not ValueError) on bad input.
        raise ValueError(
            "That PDF could not be read. Try a different file or paste the text."
        ) from exc


def _docx_text(data: bytes) -> str:
    """DOCX is a zip; pull the text out of word/document.xml (no dependency)."""
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            info = zf.getinfo("word/document.xml")
            if info.file_size > MAX_DOCX_ENTRY_BYTES:
                raise ValueError("That .docx is too large to process.")
            xml = zf.read(info).decode("utf-8", errors="ignore")
    except zipfile.BadZipFile as exc:
        raise ValueError("That file is not a valid .docx document.") from exc
    except KeyError as exc:
        raise ValueError("That .docx has no readable document body.") from exc
    xml = re.sub(r"</w:p>", "\n", xml)
    xml = re.sub(r"<[^>]+>", "", xml)
    return xml


def _clean(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_text(filename: str, data: bytes) -> str:
    """Return plain text for a supported resume file, or raise ValueError."""
    name = (filename or "").lower()
    ext = os.path.splitext(name)[1]
    if ext not in SUPPORTED_EXT:
        raise ValueError(
            "Unsupported file type. Please upload "
            + ", ".join(sorted(SUPPORTED_EXT))
            + " (or paste the text)."
        )

    if ext == ".pdf":
        text = _pdf_text(data)
    elif ext == ".docx":
        text = _docx_text(data)
    else:
        text = _decode(data)

    text = _clean(text)
    if not text:
        raise ValueError(
            "Could not read any text from that file. Try a .pdf, .docx or .txt."
        )
    return text


def load() -> dict | None:
    if not config.RESUME_PATH.exists():
        return None
    try:
        return json.loads(config.RESUME_PATH.read_text(encoding="utf-8"))
    except Exception:
        return None


def save(filename: str, text: str) -> dict:
    record = {
        "filename": filename,
        "chars": len(text),
        "uploaded_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "text": text,
    }
    config.RESUME_PATH.write_text(
        json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return record


def clear() -> None:
    try:
        config.RESUME_PATH.unlink()
    except FileNotFoundError:
        pass


def context() -> str:
    """Resume text to inject into prompts (truncated), or '' when none."""
    rec = load()
    if not rec:
        return ""
    text = rec.get("text", "")
    if len(text) > MAX_CONTEXT_CHARS:
        text = text[:MAX_CONTEXT_CHARS] + "\n...[truncated]"
    return text


def info() -> dict | None:
    rec = load()
    if not rec:
        return None
    text = rec.get("text", "")
    return {
        "filename": rec.get("filename", ""),
        "chars": rec.get("chars", len(text)),
        "uploaded_at": rec.get("uploaded_at", ""),
        "preview": _clean(text)[:280],
    }
