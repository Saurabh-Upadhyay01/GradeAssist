from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.database.db import get_db
from backend.database.operations import update_teacher_review, get_evaluation
from backend.schemas.review import TeacherReviewUpdateRequest
from backend.api.evaluations import format_evaluation_detail

router = APIRouter(prefix="/api/review", tags=["Teacher Review"])

@router.put("/{eval_id}")
def submit_teacher_review(eval_id: str, req: TeacherReviewUpdateRequest, db: Session = Depends(get_db)):
    updated = update_teacher_review(
        db=db,
        eval_id=eval_id,
        teacher_status=req.teacher_status,
        teacher_approved_score=req.teacher_approved_score,
        teacher_notes=req.teacher_notes,
        criterion_approved_marks=req.criterion_approved_marks
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Evaluation record not found.")

    return {
        "success": True,
        "message": f"Evaluation successfully marked as '{req.teacher_status}'.",
        "evaluation": format_evaluation_detail(updated)
    }
