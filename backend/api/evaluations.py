import json
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from backend.database.db import get_db
from backend.database.operations import (
    create_assignment, create_rubric, create_submission,
    get_evaluation, list_evaluations, delete_evaluation
)
from backend.schemas.evaluation import EvaluationCreateRequest, EvaluationDetailResponse
from backend.workflow.supervisor import run_grading_workflow
from backend.config import GROQ_API_KEY

router = APIRouter(prefix="/api/evaluations", tags=["Evaluations"])

@router.post("/create")
def evaluate_submission(req: EvaluationCreateRequest, db: Session = Depends(get_db)):
    # 1. Create Assignment
    total_rubric_marks = sum(c.max_marks for c in req.rubric_criteria)
    asg = create_assignment(
        db=db,
        title=req.assignment_title,
        instructions=req.assignment_instructions or "",
        assignment_type=req.assignment_type,
        total_marks=total_rubric_marks
    )

    # 2. Create Rubric
    criteria_list = [c.dict() for c in req.rubric_criteria]
    rub = create_rubric(
        db=db,
        assignment_id=asg.id,
        name=req.rubric_name or f"{req.assignment_title} Rubric",
        criteria_data=criteria_list
    )

    # 3. Create Submission
    sub = create_submission(
        db=db,
        raw_content=req.raw_content,
        assignment_id=asg.id,
        student_identifier=req.student_identifier or "Anonymous Student",
        submission_type=req.assignment_type,
        file_name=req.file_name
    )

    # 4. Determine Demo Mode vs Live AI
    force_demo = not bool(GROQ_API_KEY) or req.is_demo

    # 5. Run Multi-Agent LangGraph Workflow
    result = run_grading_workflow(
        db=db,
        raw_content=req.raw_content,
        submission_type=req.assignment_type,
        rubric_criteria=criteria_list,
        assignment_id=asg.id,
        submission_id=sub.id,
        rubric_id=rub.id,
        student_identifier=req.student_identifier or "Anonymous Student",
        assignment_title=req.assignment_title,
        assignment_instructions=req.assignment_instructions or "",
        model_name=req.model_name or "llama-3.3-70b-versatile",
        groq_api_key=GROQ_API_KEY,
        is_demo=force_demo
    )

    if not result["success"]:
        raise HTTPException(status_code=500, detail=f"Grading workflow failed: {result['error']}")

    eval_id = result["evaluation_id"]
    eval_obj = get_evaluation(db, eval_id)
    if not eval_obj:
        raise HTTPException(status_code=500, detail="Evaluation saved could not be retrieved.")

    return format_evaluation_detail(eval_obj)

@router.get("")
def get_evaluations_list(
    status: Optional[str] = Query("all"),
    assignment_id: Optional[str] = Query("all"),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    evals = list_evaluations(db, status_filter=status, assignment_filter=assignment_id, search_query=search)
    return [
        {
            "id": e.id,
            "created_at": e.created_at.isoformat() if e.created_at else "",
            "student_identifier": e.submission.student_identifier if e.submission else "Anonymous",
            "assignment_title": e.assignment.title if e.assignment else "Assignment",
            "assignment_type": e.submission.submission_type if e.submission else "written",
            "suggested_score": e.suggested_score,
            "max_score": e.max_score,
            "percentage": e.percentage,
            "teacher_status": e.teacher_status,
            "teacher_approved_score": e.teacher_approved_score,
            "teacher_notes": e.teacher_notes,
            "is_demo": bool(e.is_demo)
        }
        for e in evals
    ]

@router.get("/{eval_id}")
def get_evaluation_by_id(eval_id: str, db: Session = Depends(get_db)):
    eval_obj = get_evaluation(db, eval_id)
    if not eval_obj:
        raise HTTPException(status_code=404, detail="Evaluation not found.")
    return format_evaluation_detail(eval_obj)

@router.delete("/{eval_id}")
def remove_evaluation(eval_id: str, db: Session = Depends(get_db)):
    ok = delete_evaluation(db, eval_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Evaluation not found or could not be deleted.")
    return {"success": True, "message": "Evaluation record deleted successfully."}

def format_evaluation_detail(e) -> dict:
    return {
        "id": e.id,
        "assignment_id": e.assignment_id,
        "submission_id": e.submission_id,
        "rubric_id": e.rubric_id,
        "student_identifier": e.submission.student_identifier if e.submission else "Anonymous",
        "assignment_title": e.assignment.title if e.assignment else "Assignment",
        "assignment_type": e.submission.submission_type if e.submission else "written",
        "raw_submission_content": e.submission.raw_content if e.submission else "",
        "file_name": e.submission.file_name if e.submission else None,
        "suggested_score": e.suggested_score,
        "max_score": e.max_score,
        "percentage": e.percentage,
        "ai_overall_feedback": e.ai_overall_feedback,
        "ai_strengths": json.loads(e.ai_strengths_json or "[]"),
        "ai_improvements": json.loads(e.ai_improvements_json or "[]"),
        "ai_recommendations": json.loads(e.ai_recommendations_json or "[]"),
        "consistency_status": e.consistency_status,
        "consistency_notes": json.loads(e.consistency_notes_json or "{}"),
        "integrity_status": e.integrity_status,
        "integrity_notes": json.loads(e.integrity_notes_json or "{}"),
        "verification_status": e.verification_status,
        "verification_notes": json.loads(e.verification_notes_json or "{}"),
        "teacher_status": e.teacher_status,
        "teacher_approved_score": e.teacher_approved_score,
        "teacher_notes": e.teacher_notes,
        "is_demo": bool(e.is_demo),
        "model_used": e.model_used,
        "created_at": e.created_at.isoformat() if e.created_at else "",
        "criterion_scores": [
            {
                "id": cs.id,
                "criterion_id": cs.criterion_id,
                "criterion_name": cs.criterion_name,
                "max_marks": cs.max_marks,
                "ai_suggested_marks": cs.ai_suggested_marks,
                "teacher_approved_marks": cs.teacher_approved_marks,
                "justification": cs.justification,
                "evidence": cs.evidence
            }
            for cs in e.criterion_scores
        ]
    }
