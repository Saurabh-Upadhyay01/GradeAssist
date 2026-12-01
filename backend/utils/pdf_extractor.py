import io
from typing import Dict, Any

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None

try:
    import pypdf
except ImportError:
    pypdf = None


def _extract_pages_with_pymupdf(pdf_bytes: bytes, max_pages: int):
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    page_count = len(doc)
    extracted_pages = []
    total_chars = 0
    for page_idx in range(min(page_count, max_pages)):
        page_text = doc[page_idx].get_text("text").strip()
        total_chars += len(page_text)
        if page_text:
            extracted_pages.append(f"--- Page {page_idx + 1} ---\n{page_text}")
    doc.close()
    return page_count, extracted_pages, total_chars


def _extract_pages_with_pypdf(pdf_bytes: bytes, max_pages: int):
    reader = pypdf.PdfReader(io.BytesIO(pdf_bytes))
    page_count = len(reader.pages)
    extracted_pages = []
    total_chars = 0
    for page_idx in range(min(page_count, max_pages)):
        page_text = (reader.pages[page_idx].extract_text() or "").strip()
        total_chars += len(page_text)
        if page_text:
            extracted_pages.append(f"--- Page {page_idx + 1} ---\n{page_text}")
    return page_count, extracted_pages, total_chars


def extract_text_from_pdf_bytes(pdf_bytes: bytes, max_pages: int = 50) -> Dict[str, Any]:
    if not pdf_bytes:
        return {
            "success": False,
            "text": "",
            "page_count": 0,
            "char_count": 0,
            "is_scanned_or_empty": True,
            "error_message": "The uploaded PDF file is empty (0 bytes)."
        }

    try:
        if fitz is not None:
            page_count, extracted_pages, total_chars = _extract_pages_with_pymupdf(pdf_bytes, max_pages)
        elif pypdf is not None:
            page_count, extracted_pages, total_chars = _extract_pages_with_pypdf(pdf_bytes, max_pages)
        else:
            raise RuntimeError("No PDF extraction library (pymupdf or pypdf) is installed.")

        if page_count == 0:
            return {
                "success": False,
                "text": "",
                "page_count": 0,
                "char_count": 0,
                "is_scanned_or_empty": True,
                "error_message": "The PDF document contains 0 pages."
            }

        combined_text = "\n\n".join(extracted_pages).strip()
        avg_chars_per_page = total_chars / page_count if page_count > 0 else 0
        if total_chars == 0 or avg_chars_per_page < 10:
            return {
                "success": False,
                "text": "",
                "page_count": page_count,
                "char_count": total_chars,
                "is_scanned_or_empty": True,
                "error_message": (
                    f"No extractable text found in this PDF ({page_count} pages analyzed). "
                    "This appears to be a scanned image or non-OCR document. "
                    "Please provide an OCR-processed PDF, a .txt file, or paste text directly."
                )
            }

        warning = None
        if page_count > max_pages:
            warning = f"PDF exceeded page limit ({max_pages} pages). Only the first {max_pages} pages were processed."

        return {
            "success": True,
            "text": combined_text,
            "page_count": page_count,
            "char_count": total_chars,
            "is_scanned_or_empty": False,
            "warning": warning,
            "error_message": None
        }

    except Exception as e:
        return {
            "success": False,
            "text": "",
            "page_count": 0,
            "char_count": 0,
            "is_scanned_or_empty": True,
            "error_message": f"Failed to extract text from PDF: {str(e)}"
        }
