from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from backend.database.db import get_db
from backend.database.operations import get_evaluation
from backend.api.evaluations import format_evaluation_detail
from backend.utils.pdf_generator import generate_evaluation_pdf_report

router = APIRouter(prefix="/api/reports", tags=["Reports"])

@router.get("/{eval_id}/pdf")
def export_evaluation_pdf(eval_id: str, db: Session = Depends(get_db)):
    eval_obj = get_evaluation(db, eval_id)
    if not eval_obj:
        raise HTTPException(status_code=404, detail="Evaluation not found.")

    eval_dict = format_evaluation_detail(eval_obj)
    pdf_bytes = generate_evaluation_pdf_report(eval_dict)

    student_clean = (eval_dict.get("student_identifier") or "Student").replace(" ", "_")
    filename = f"GradeAssist_Report_{student_clean}_{eval_id[:8]}.pdf"

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )
