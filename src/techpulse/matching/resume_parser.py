"""
In-memory resume file validation and text extraction utilities.

Supports PDF, DOCX, TXT, and Markdown resumes without writing uploaded bytes
to disk.
"""

from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path
from typing import Optional

import docx
import pypdf

MAX_RESUME_BYTES: int = 5 * 1024 * 1024  # 5 MB
# A small file can expand into a very large one, so limit what comes out as well.
MAX_PDF_PAGES: int = 100
MAX_DOCX_UNPACKED_BYTES: int = 50 * 1024 * 1024  # 50 MB
MAX_RESUME_CHARS: int = 200_000  # Same limit as pasted text (ResumeTextRequest)
ALLOWED_EXTENSIONS: set[str] = {".pdf", ".docx", ".txt", ".md"}

_PDF_MAGIC = b"%PDF"
_DOCX_MAGIC = b"PK\x03\x04"


class ResumeParseError(Exception):
    """Base exception raised when a resume file cannot be validated or parsed."""


class UnsupportedFileTypeError(ResumeParseError):
    """Raised when an uploaded resume has an unsupported file extension."""


class FileTooLargeError(ResumeParseError):
    """Raised when a resume exceeds a limit on size, pages, unpacked size, or text length."""


class EmptyDocumentError(ResumeParseError):
    """Raised when a resume file or extracted text is empty."""


class CorruptedDocumentError(ResumeParseError):
    """Raised when a resume file is malformed, corrupted, or password-protected."""


def validate_resume_file(filename: str, size: int) -> str:
    """
    Validate a resume filename extension and byte size.

    Args:
        filename: Original filename provided by the client.
        size: Payload size in bytes.

    Returns:
        Normalized lowercase file extension (e.g. '.pdf').

    Raises:
        UnsupportedFileTypeError: If extension is not in ALLOWED_EXTENSIONS.
        FileTooLargeError: If size exceeds MAX_RESUME_BYTES.
        EmptyDocumentError: If size is 0 (or negative).
    """
    ext = Path(filename or "").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise UnsupportedFileTypeError(
            f"Unsupported file type '{ext or 'unknown'}'. Allowed types: {allowed}."
        )
    if size > MAX_RESUME_BYTES:
        max_mb = MAX_RESUME_BYTES // (1024 * 1024)
        raise FileTooLargeError(
            f"Resume file exceeds maximum allowed size of {max_mb} MB."
        )
    if size <= 0:
        raise EmptyDocumentError("Uploaded resume file is empty.")
    return ext


def _check_text_length(char_count: int) -> None:
    """Raise FileTooLargeError if a resume holds more text than MAX_RESUME_CHARS."""
    if char_count > MAX_RESUME_CHARS:
        raise FileTooLargeError(
            f"Resume contains more than {MAX_RESUME_CHARS:,} characters of text."
        )


def _normalize_extracted_text(raw_text: str) -> str:
    """Normalize line endings, null bytes, and excessive whitespace."""
    cleaned = raw_text.replace("\x00", "")
    cleaned = cleaned.replace("\r\n", "\n").replace("\r", "\n")
    lines = [re.sub(r"[^\S\n]+", " ", line).strip() for line in cleaned.split("\n")]
    cleaned = "\n".join(lines)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def _extract_pdf_text(content: bytes) -> str:
    """Extract text from an in-memory PDF payload using pypdf."""
    try:
        reader = pypdf.PdfReader(io.BytesIO(content))
        if reader.is_encrypted:
            try:
                decrypted = reader.decrypt("")
            except Exception as exc:
                raise CorruptedDocumentError(
                    "Password-protected PDF files are not supported."
                ) from exc
            if not decrypted:
                raise CorruptedDocumentError(
                    "Password-protected PDF files are not supported."
                )

        if len(reader.pages) > MAX_PDF_PAGES:
            raise FileTooLargeError(f"Resume PDF has more than {MAX_PDF_PAGES} pages.")

        pages: list[str] = []
        char_count = 0
        for page in reader.pages:
            page_text = page.extract_text() or ""
            char_count += len(page_text)
            _check_text_length(char_count)
            pages.append(page_text)
        return "\n".join(pages)
    except ResumeParseError:
        raise
    except Exception as exc:
        raise CorruptedDocumentError(
            "Unable to read PDF file. The document may be corrupted or malformed."
        ) from exc


def _extract_docx_text(content: bytes) -> str:
    """Extract paragraph and table text from an in-memory DOCX payload."""
    try:
        # zipfile never reads more than the size declared here, so the sum is a real limit.
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            unpacked_bytes = sum(entry.file_size for entry in archive.infolist())
        if unpacked_bytes > MAX_DOCX_UNPACKED_BYTES:
            raise FileTooLargeError("Resume DOCX is too large once unpacked.")

        document = docx.Document(io.BytesIO(content))
        parts: list[str] = []

        for paragraph in document.paragraphs:
            text = paragraph.text.strip()
            if text:
                parts.append(text)

        for table in document.tables:
            for row in table.rows:
                row_values: list[str] = []
                prev_value: Optional[str] = None
                for cell in row.cells:
                    cell_text = cell.text.strip()
                    # Merged cells in python-docx repeat the same adjacent cell content
                    if cell_text != prev_value:
                        if cell_text:
                            row_values.append(cell_text)
                        prev_value = cell_text
                if row_values:
                    parts.append(" | ".join(row_values))

        return "\n".join(parts)
    except ResumeParseError:
        raise
    except Exception as exc:
        raise CorruptedDocumentError(
            "Unable to read DOCX file. The document may be corrupted or malformed."
        ) from exc


def _decode_plain_text(content: bytes) -> str:
    """Decode TXT or Markdown bytes as UTF-8 with Latin-1 fallback."""
    try:
        return content.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        return content.decode("latin-1")


_EXTRACTORS = {
    ".txt": _decode_plain_text,
    ".md": _decode_plain_text,
}


def extract_text_from_bytes(filename: str, content: bytes) -> str:
    """
    Validate and extract normalized plain text from an in-memory resume file.

    Args:
        filename: Original filename used to determine the format.
        content: Raw file bytes.

    Returns:
        Normalized extracted plain text.

    Raises:
        UnsupportedFileTypeError: If the extension is unsupported.
        FileTooLargeError: If the file or its extracted text exceeds a size limit.
        EmptyDocumentError: If content or extracted text is empty.
        CorruptedDocumentError: If magic bytes fail or document parsing fails.
    """
    ext = validate_resume_file(filename, len(content))

    if ext == ".pdf":
        if not content.startswith(_PDF_MAGIC):
            raise CorruptedDocumentError(
                "Invalid PDF file header. The file is corrupted or not a valid PDF."
            )
        raw_text = _extract_pdf_text(content)
    elif ext == ".docx":
        if not content.startswith(_DOCX_MAGIC):
            raise CorruptedDocumentError(
                "Invalid DOCX file header. The file is corrupted or not a valid DOCX."
            )
        raw_text = _extract_docx_text(content)
    else:
        raw_text = _EXTRACTORS[ext](content)

    normalized = _normalize_extracted_text(raw_text)
    if not normalized:
        if ext == ".pdf":
            raise EmptyDocumentError(
                "No extractable text found in PDF. Scanned or image-only PDFs are "
                "not supported yet — please upload a text-based PDF or use Paste Text."
            )
        raise EmptyDocumentError("No readable text content found in the uploaded file.")

    _check_text_length(len(normalized))
    return normalized
