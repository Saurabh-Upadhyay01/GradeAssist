from typing import Dict, Any
import fitz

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
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        page_count = len(doc)
        
        if page_count == 0:
            return {
                "success": False,
                "text": "",
                "page_count": 0,
                "char_count": 0,
                "is_scanned_or_empty": True,
                "error_message": "The PDF document contains 0 pages."
            }

        extracted_pages = []
        total_chars = 0
        pages_to_read = min(page_count, max_pages)

        for page_idx in range(pages_to_read):
            page = doc[page_idx]
            page_text = page.get_text("text").strip()
            total_chars += len(page_text)
            if page_text:
                extracted_pages.append(f"--- Page {page_idx + 1} ---\n{page_text}")

        doc.close()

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
