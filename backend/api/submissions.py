import os
import io
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from backend.utils.pdf_extractor import extract_text_from_pdf_bytes
from backend.utils.validators import validate_python_code_statically
from backend.utils.helpers import SAMPLE_RUBRICS, SAMPLE_SUBMISSIONS
from backend.config import MAX_FILE_SIZE

router = APIRouter(prefix="/api/submissions", tags=["Submissions"])

@router.post("/upload")
async def upload_submission_file(file: UploadFile = File(...)):
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File exceeds maximum size of 15MB.")

    filename = file.filename or "unknown_file"
    ext = os.path.splitext(filename)[1].lower()

    if ext == ".pdf":
        result = extract_text_from_pdf_bytes(contents)
        if not result["success"]:
            raise HTTPException(status_code=422, detail=result["error_message"])
        return {
            "file_name": filename,
            "submission_type": "written",
            "extracted_text": result["text"],
            "page_count": result["page_count"],
            "warning": result.get("warning")
        }
    elif ext == ".py":
        try:
            text = contents.decode("utf-8", errors="replace")
            static_check = validate_python_code_statically(text)
            return {
                "file_name": filename,
                "submission_type": "python",
                "extracted_text": text,
                "static_analysis": static_check
            }
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to read Python file: {str(e)}")
    elif ext in [".txt", ".md"]:
        try:
            text = contents.decode("utf-8", errors="replace")
            return {
                "file_name": filename,
                "submission_type": "written",
                "extracted_text": text
            }
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to read text file: {str(e)}")
    else:
        raise HTTPException(status_code=400, detail="Unsupported file format. Please upload PDF, TXT, or Python (.py) files.")

@router.post("/validate-code")
def validate_code(code_str: str = Form(...)):
    return validate_python_code_statically(code_str)

@router.get("/samples")
def get_sample_data():
    return {
        "rubrics": SAMPLE_RUBRICS,
        "submissions": SAMPLE_SUBMISSIONS
    }
