"""
Unit tests for in-memory resume parsing (`techpulse.matching.resume_parser`).
"""

from __future__ import annotations

import io
import sys
import unittest
import zipfile
from pathlib import Path
from unittest.mock import MagicMock, patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import docx

from techpulse.matching.resume_parser import (
    MAX_DOCX_UNPACKED_BYTES,
    MAX_PDF_PAGES,
    MAX_RESUME_BYTES,
    MAX_RESUME_CHARS,
    CorruptedDocumentError,
    EmptyDocumentError,
    FileTooLargeError,
    UnsupportedFileTypeError,
    extract_text_from_bytes,
    validate_resume_file,
)


def _build_docx_bytes() -> bytes:
    """Create a real in-memory DOCX document containing paragraphs and a table."""
    document = docx.Document()
    document.add_paragraph("Senior Python Backend Engineer")
    document.add_paragraph("   ")
    document.add_paragraph("Built APIs with FastAPI and PostgreSQL.")

    table = document.add_table(rows=2, cols=3)
    # Simulate merged cells returning repeated adjacent values in row 0
    table.cell(0, 0).text = "Cloud"
    table.cell(0, 1).text = "Cloud"
    table.cell(0, 2).text = "AWS"
    table.cell(1, 0).text = "Docker"
    table.cell(1, 1).text = "Kubernetes"
    table.cell(1, 2).text = "Terraform"

    buf = io.BytesIO()
    document.save(buf)
    return buf.getvalue()


class TestResumeParser(unittest.TestCase):
    """Test suite for resume validation and multi-format text extraction."""

    def test_validate_resume_file_accepts_allowed_extensions_case_insensitive(self):
        self.assertEqual(validate_resume_file("Resume.PDF", 1024), ".pdf")
        self.assertEqual(validate_resume_file("cv.Docx", 2048), ".docx")
        self.assertEqual(validate_resume_file("notes.txt", 10), ".txt")
        self.assertEqual(validate_resume_file("profile.MD", 10), ".md")

    def test_validate_resume_file_rejects_unsupported_extensions(self):
        for bad_name in ("malware.exe", "photo.jpg", "no_extension", ""):
            with self.subTest(filename=bad_name):
                with self.assertRaises(UnsupportedFileTypeError):
                    validate_resume_file(bad_name, 100)

    def test_validate_resume_file_rejects_oversized_and_empty(self):
        with self.assertRaises(FileTooLargeError):
            validate_resume_file("resume.pdf", MAX_RESUME_BYTES + 1)

        with self.assertRaises(EmptyDocumentError):
            validate_resume_file("resume.txt", 0)

    def test_extract_txt_and_md_utf8_and_latin1(self):
        utf8_text = "# Jane Doe\nSkills: Python, SQL, Café Systems"
        self.assertEqual(
            extract_text_from_bytes("resume.md", utf8_text.encode("utf-8")),
            "# Jane Doe\nSkills: Python, SQL, Café Systems",
        )

        # Latin-1 byte sequence invalid in UTF-8 (e.g. 0xe9 = 'é')
        latin1_bytes = "Résumé: Python & PostgreSQL".encode("latin-1")
        extracted = extract_text_from_bytes("resume.txt", latin1_bytes)
        self.assertEqual(extracted, "Résumé: Python & PostgreSQL")

    def test_extract_docx_paragraphs_and_table_dedup(self):
        docx_bytes = _build_docx_bytes()
        extracted = extract_text_from_bytes("candidate.docx", docx_bytes)
        self.assertIn("Senior Python Backend Engineer", extracted)
        self.assertIn("Built APIs with FastAPI and PostgreSQL.", extracted)
        # Adjacent duplicate "Cloud" cell should appear once in row 0
        self.assertIn("Cloud | AWS", extracted)
        self.assertNotIn("Cloud | Cloud", extracted)
        self.assertIn("Docker | Kubernetes | Terraform", extracted)

    def test_extract_pdf_text_with_mocked_reader(self):
        page1 = MagicMock()
        page1.extract_text.return_value = "Alice Engineer\nPython, FastAPI"
        page2 = MagicMock()
        page2.extract_text.return_value = "AWS, Docker"

        mock_reader = MagicMock()
        mock_reader.is_encrypted = False
        mock_reader.pages = [page1, page2]

        with patch("techpulse.matching.resume_parser.pypdf.PdfReader", return_value=mock_reader):
            text = extract_text_from_bytes("alice.pdf", b"%PDF-1.4 dummy content")

        self.assertEqual(text, "Alice Engineer\nPython, FastAPI\nAWS, Docker")

    def test_extract_pdf_encrypted_raises_corrupted_error(self):
        mock_reader = MagicMock()
        mock_reader.is_encrypted = True
        mock_reader.decrypt.return_value = 0

        with patch("techpulse.matching.resume_parser.pypdf.PdfReader", return_value=mock_reader):
            with self.assertRaises(CorruptedDocumentError) as ctx:
                extract_text_from_bytes("locked.pdf", b"%PDF-1.4 encrypted")
        self.assertIn("Password-protected", str(ctx.exception))

    def test_extract_pdf_empty_or_scanned_raises_empty_document_error(self):
        blank_page = MagicMock()
        blank_page.extract_text.return_value = "   \n  "
        mock_reader = MagicMock()
        mock_reader.is_encrypted = False
        mock_reader.pages = [blank_page]

        with patch("techpulse.matching.resume_parser.pypdf.PdfReader", return_value=mock_reader):
            with self.assertRaises(EmptyDocumentError) as ctx:
                extract_text_from_bytes("scanned.pdf", b"%PDF-1.4 scanned")
        self.assertIn("Scanned or image-only PDFs", str(ctx.exception))
        self.assertIn("Paste Text", str(ctx.exception))

    def test_magic_byte_mismatch_raises_corrupted_document_error(self):
        with self.assertRaises(CorruptedDocumentError):
            extract_text_from_bytes("fake.pdf", b"NOT_A_PDF_HEADER")

        with self.assertRaises(CorruptedDocumentError):
            extract_text_from_bytes("fake.docx", b"NOT_A_ZIP_HEADER")

    def test_oversized_and_empty_bytes(self):
        with self.assertRaises(FileTooLargeError):
            extract_text_from_bytes("big.txt", b"a" * (MAX_RESUME_BYTES + 1))

        with self.assertRaises(EmptyDocumentError):
            extract_text_from_bytes("empty.txt", b"")

        with self.assertRaises(EmptyDocumentError):
            extract_text_from_bytes("whitespace.txt", b"   \r\n\t  ")

    def test_docx_that_unpacks_too_large_is_rejected_before_parsing(self):
        buf = io.BytesIO(_build_docx_bytes())
        with zipfile.ZipFile(buf, "a", zipfile.ZIP_DEFLATED) as archive:
            with archive.open("word/media/filler.bin", "w") as entry:
                for _ in range(MAX_DOCX_UNPACKED_BYTES // (1024 * 1024) + 1):
                    entry.write(bytes(1024 * 1024))
        self.assertLess(len(buf.getvalue()), MAX_RESUME_BYTES)
        with patch("techpulse.matching.resume_parser.docx.Document") as document:
            with self.assertRaises(FileTooLargeError):
                extract_text_from_bytes("bomb.docx", buf.getvalue())
        document.assert_not_called()

    def test_pdf_page_and_text_limits(self):
        page = MagicMock()
        page.extract_text.return_value = "a" * (MAX_RESUME_CHARS // 2 + 1)
        for pages, reads in (([page] * (MAX_PDF_PAGES + 1), 0), ([page] * 10, 2)):
            page.extract_text.reset_mock()
            reader = MagicMock(is_encrypted=False, pages=pages)
            with patch("techpulse.matching.resume_parser.pypdf.PdfReader", return_value=reader):
                with self.assertRaises(FileTooLargeError):
                    extract_text_from_bytes("long.pdf", b"%PDF-1.4")
            self.assertEqual(page.extract_text.call_count, reads)

    def test_text_length_limit(self):
        at_limit = b"a" * MAX_RESUME_CHARS
        self.assertEqual(len(extract_text_from_bytes("ok.txt", at_limit)), MAX_RESUME_CHARS)
        with self.assertRaises(FileTooLargeError):
            extract_text_from_bytes("long.txt", at_limit + b"a")

    def test_whitespace_and_null_byte_normalization(self):
        raw = b"  Python\x00   Developer \r\n\r\n\r\n\r\n  FastAPI\t\tPostgreSQL  \r  AWS "
        normalized = extract_text_from_bytes("clean.txt", raw)
        self.assertEqual(normalized, "Python Developer\n\nFastAPI PostgreSQL\nAWS")


if __name__ == "__main__":
    unittest.main()
