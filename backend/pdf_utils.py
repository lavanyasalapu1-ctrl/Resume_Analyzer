"""
pdf_utils.py
------------
Handles safe PDF validation and text extraction for the Resume Analyzer.

Design goals (see docs/PRIVACY_SECURITY.md):
- Never trust the uploaded file's extension or MIME type alone.
- Reject files that are too large, empty, encrypted, or not real PDFs.
- Extract text robustly across multiple pages / layouts.
- Clearly flag resumes that have little or no extractable text (e.g. scanned
  image-only PDFs) instead of silently producing a misleading analysis.
"""

import io
import pdfplumber
from PyPDF2 import PdfReader
from PyPDF2.errors import PdfReadError

MIN_READABLE_CHARS = 200  # below this, we treat the PDF as "not enough text"
MAX_PAGES = 15            # sane upper bound for a resume


class PDFValidationError(Exception):
    """Raised when an uploaded file fails validation before analysis."""
    pass


def validate_pdf_bytes(file_bytes: bytes, max_size_mb: int = 8) -> None:
    """Basic structural / safety validation before we attempt extraction."""
    if not file_bytes:
        raise PDFValidationError("The uploaded file is empty.")

    size_mb = len(file_bytes) / (1024 * 1024)
    if size_mb > max_size_mb:
        raise PDFValidationError(
            f"File is too large ({size_mb:.1f} MB). Max allowed is {max_size_mb} MB."
        )

    # PDF files must start with the %PDF- magic bytes. This blocks disguised
    # non-PDF uploads (e.g. a renamed .exe or .html file).
    if not file_bytes.lstrip()[:5] == b"%PDF-":
        raise PDFValidationError("The uploaded file does not appear to be a valid PDF.")

    try:
        reader = PdfReader(io.BytesIO(file_bytes))
    except PdfReadError:
        raise PDFValidationError("The PDF could not be parsed. It may be corrupted.")

    if reader.is_encrypted:
        raise PDFValidationError(
            "This PDF is password-protected. Please upload an unlocked version."
        )

    if len(reader.pages) == 0:
        raise PDFValidationError("The PDF has no pages.")

    if len(reader.pages) > MAX_PAGES:
        raise PDFValidationError(
            f"This PDF has {len(reader.pages)} pages, which is unusual for a resume. "
            f"Please upload a resume with {MAX_PAGES} pages or fewer."
        )


def extract_text_from_pdf(file_bytes: bytes) -> dict:
    """
    Extracts text from a validated PDF.

    Returns a dict:
      {
        "text": "<full extracted text>",
        "page_count": int,
        "char_count": int,
        "sufficient_text": bool   # False => resume likely scanned / image-only
      }
    """
    pages_text = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        page_count = len(pdf.pages)
        for page in pdf.pages:
            extracted = page.extract_text() or ""
            pages_text.append(extracted.strip())

    full_text = "\n\n".join(t for t in pages_text if t)
    char_count = len(full_text)

    return {
        "text": full_text,
        "page_count": page_count,
        "char_count": char_count,
        "sufficient_text": char_count >= MIN_READABLE_CHARS,
    }
