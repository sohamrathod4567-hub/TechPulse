"""
TechPulse matching package.

Exports resume parsing, validation, exception types, and skill analysis helpers.
"""

from techpulse.matching.resume_extractor import (
    SHORT_TEXT_WARNING_CHARS,
    TEXT_PREVIEW_LIMIT,
    analyze_resume_text,
)
from techpulse.matching.resume_parser import (
    ALLOWED_EXTENSIONS,
    MAX_RESUME_BYTES,
    CorruptedDocumentError,
    EmptyDocumentError,
    FileTooLargeError,
    ResumeParseError,
    UnsupportedFileTypeError,
    extract_text_from_bytes,
    validate_resume_file,
)

__all__ = [
    "ALLOWED_EXTENSIONS",
    "MAX_RESUME_BYTES",
    "SHORT_TEXT_WARNING_CHARS",
    "TEXT_PREVIEW_LIMIT",
    "CorruptedDocumentError",
    "EmptyDocumentError",
    "FileTooLargeError",
    "ResumeParseError",
    "UnsupportedFileTypeError",
    "analyze_resume_text",
    "extract_text_from_bytes",
    "validate_resume_file",
]
