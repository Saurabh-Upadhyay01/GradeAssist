import json
import uuid
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.database.models import (
    Assignment, Rubric, RubricCriterion, Submission,
    Evaluation, EvaluationCriterionScore
)

def gen_id(prefix: str = "") -> str:
    short_uuid = uuid.uuid4().hex[:12]
    return f"{prefix}_{short_uuid}" if prefix else short_uuid

# --- Assignment Operations ---

def create_assignment(db: Session, title: str, instructions: str, assignment_type: str = "written", total_marks: float = 100.0) -> Assignment:
    asg = Assignment(
        id=gen_id("asg"),
        title=title.strip(),
        instructions=instructions.strip() if instructions else "",
        assignment_type=assignment_type,
        total_marks=float(total_marks)
    )
    db.add(asg)
    db.commit()
    db.refresh(asg)
    return asg

def get_assignment(db: Session, assignment_id: str) -> Optional[Assignment]:
    return db.query(Assignment).filter(Assignment.id == assignment_id).first()

def list_assignments(db: Session) -> List[Assignment]:
    return db.query(Assignment).order_by(Assignment.created_at.desc()).all()

# --- Rubric Operations ---

def create_rubric(db: Session, assignment_id: Optional[str], name: str, criteria_data: List[Dict[str, Any]]) -> Rubric:
    rub = Rubric(
        id=gen_id("rub"),
        assignment_id=assignment_id,
        name=name.strip()
    )
    db.add(rub)
    db.flush()

    for idx, c in enumerate(criteria_data):
        crit = RubricCriterion(
            id=gen_id("crit"),
            rubric_id=rub.id,
            criterion_name=c.get("criterion_name", f"Criterion {idx+1}").strip(),
            description=c.get("description", "").strip(),
            max_marks=float(c.get("max_marks", 10.0)),
            order_index=idx
        )
        db.add(crit)

    db.commit()
    db.refresh(rub)
    return rub

def get_rubric(db: Session, rubric_id: str) -> Optional[Rubric]:
    return db.query(Rubric).filter(Rubric.id == rubric_id).first()

# --- Submission Operations ---

def create_submission(
    db: Session,
    raw_content: str,
    assignment_id: Optional[str] = None,
    student_identifier: str = "Anonymous Student",
    submission_type: str = "written",
    file_name: Optional[str] = None
) -> Submission:
    sub = Submission(
        id=gen_id("sub"),
        assignment_id=assignment_id,
        student_identifier=student_identifier.strip() or "Anonymous Student",
        submission_type=submission_type,
        raw_content=raw_content,
        file_name=file_name,
        word_count=len(raw_content.split())
    )
    db.add(sub)
    db.commit()
    db.refresh(sub)
    return sub

def get_submission(db: Session, submission_id: str) -> Optional[Submission]:
    return db.query(Submission).filter(Submission.id == submission_id).first()

# --- Evaluation Operations ---

def create_evaluation(
    db: Session,
    assignment_id: Optional[str],
    submission_id: str,
    rubric_id: str,
    suggested_score: float,
    max_score: float,
    percentage: float,
    criterion_scores_data: List[Dict[str, Any]],
    ai_overall_feedback: str = "",
    ai_strengths: Optional[List[str]] = None,
    ai_improvements: Optional[List[str]] = None,
    ai_recommendations: Optional[List[str]] = None,
    consistency_status: str = "verified",
    consistency_notes: Optional[Dict[str, Any]] = None,
    integrity_status: str = "clear",
    integrity_notes: Optional[Dict[str, Any]] = None,
    verification_status: str = "verified",
    verification_notes: Optional[Dict[str, Any]] = None,
    raw_agent_outputs: Optional[Dict[str, Any]] = None,
    is_demo: bool = False,
    model_used: str = "llama-3.3-70b-versatile"
) -> Evaluation:
    eval_obj = Evaluation(
        id=gen_id("eval"),
        assignment_id=assignment_id,
        submission_id=submission_id,
        rubric_id=rubric_id,
        suggested_score=float(suggested_score),
        max_score=float(max_score),
        percentage=float(percentage),
        ai_overall_feedback=ai_overall_feedback,
        ai_strengths_json=json.dumps(ai_strengths or []),
        ai_improvements_json=json.dumps(ai_improvements or []),
        ai_recommendations_json=json.dumps(ai_recommendations or []),
        consistency_status=consistency_status,
        consistency_notes_json=json.dumps(consistency_notes or {}),
        integrity_status=integrity_status,
        integrity_notes_json=json.dumps(integrity_notes or {}),
        verification_status=verification_status,
        verification_notes_json=json.dumps(verification_notes or {}),
        teacher_status="pending_review",
        raw_agent_outputs_json=json.dumps(raw_agent_outputs or {}),
        is_demo=1 if is_demo else 0,
        model_used=model_used
    )
    db.add(eval_obj)
    db.flush()

    for cs in criterion_scores_data:
        crit_score = EvaluationCriterionScore(
            id=gen_id("ecs"),
            evaluation_id=eval_obj.id,
            criterion_id=cs.get("criterion_id"),
            criterion_name=cs.get("criterion_name", "Criterion"),
            max_marks=float(cs.get("max_marks", 10.0)),
            ai_suggested_marks=float(cs.get("ai_suggested_marks", 0.0)),
            justification=cs.get("justification", ""),
            evidence=cs.get("evidence", "")
        )
        db.add(crit_score)

    db.commit()
    db.refresh(eval_obj)
    return eval_obj

def get_evaluation(db: Session, eval_id: str) -> Optional[Evaluation]:
    return db.query(Evaluation).filter(Evaluation.id == eval_id).first()

def list_evaluations(
    db: Session,
    status_filter: Optional[str] = None,
    assignment_filter: Optional[str] = None,
    search_query: Optional[str] = None
) -> List[Evaluation]:
    q = db.query(Evaluation).join(Submission, Evaluation.submission_id == Submission.id, isouter=True)
    if status_filter and status_filter != "all":
        q = q.filter(Evaluation.teacher_status == status_filter)
    if assignment_filter and assignment_filter != "all":
        q = q.filter(Evaluation.assignment_id == assignment_filter)
    if search_query:
        wildcard = f"%{search_query.strip()}%"
        q = q.filter(
            (Submission.student_identifier.ilike(wildcard)) |
            (Evaluation.id.ilike(wildcard))
        )
    return q.order_by(Evaluation.created_at.desc()).all()

def update_teacher_review(
    db: Session,
    eval_id: str,
    teacher_status: str,
    teacher_approved_score: Optional[float] = None,
    teacher_notes: Optional[str] = None,
    criterion_approved_marks: Optional[Dict[str, float]] = None
) -> Optional[Evaluation]:
    eval_obj = db.query(Evaluation).filter(Evaluation.id == eval_id).first()
    if not eval_obj:
        return None

    eval_obj.teacher_status = teacher_status
    if teacher_approved_score is not None:
        eval_obj.teacher_approved_score = float(teacher_approved_score)
    if teacher_notes is not None:
        eval_obj.teacher_notes = teacher_notes

    if criterion_approved_marks:
        for score_id, marks in criterion_approved_marks.items():
            cs = db.query(EvaluationCriterionScore).filter(
                (EvaluationCriterionScore.id == score_id) |
                (EvaluationCriterionScore.criterion_id == score_id)
            ).filter(EvaluationCriterionScore.evaluation_id == eval_id).first()
            if cs:
                cs.teacher_approved_marks = float(marks)

    db.commit()
    db.refresh(eval_obj)
    return eval_obj

def delete_evaluation(db: Session, eval_id: str) -> bool:
    eval_obj = db.query(Evaluation).filter(Evaluation.id == eval_id).first()
    if not eval_obj:
        return False
    db.delete(eval_obj)
    db.commit()
    return True

def get_dashboard_stats(db: Session) -> Dict[str, Any]:
    total_evals = db.query(func.count(Evaluation.id)).scalar() or 0
    total_submissions = db.query(func.count(Submission.id)).scalar() or 0
    total_assignments = db.query(func.count(Assignment.id)).scalar() or 0
    
    pending_reviews = db.query(func.count(Evaluation.id)).filter(Evaluation.teacher_status == "pending_review").scalar() or 0
    approved_evals = db.query(func.count(Evaluation.id)).filter(Evaluation.teacher_status == "approved").scalar() or 0
    rejected_evals = db.query(func.count(Evaluation.id)).filter(Evaluation.teacher_status == "rejected").scalar() or 0

    avg_score = db.query(func.avg(Evaluation.percentage)).scalar()
    avg_score = round(float(avg_score), 1) if avg_score is not None else 0.0

    score_dist = {
        "90-100%": db.query(func.count(Evaluation.id)).filter(Evaluation.percentage >= 90).scalar() or 0,
        "80-89%": db.query(func.count(Evaluation.id)).filter(Evaluation.percentage >= 80, Evaluation.percentage < 90).scalar() or 0,
        "70-79%": db.query(func.count(Evaluation.id)).filter(Evaluation.percentage >= 70, Evaluation.percentage < 80).scalar() or 0,
        "60-69%": db.query(func.count(Evaluation.id)).filter(Evaluation.percentage >= 60, Evaluation.percentage < 70).scalar() or 0,
        "Below 60%": db.query(func.count(Evaluation.id)).filter(Evaluation.percentage < 60).scalar() or 0,
    }

    recent_evals = db.query(Evaluation).order_by(Evaluation.created_at.desc()).limit(5).all()

    recent_list = []
    for r in recent_evals:
        student_id = r.submission.student_identifier if r.submission else "Anonymous"
        asg_title = r.assignment.title if r.assignment else "Assignment"
        recent_list.append({
            "id": r.id,
            "created_at": r.created_at.isoformat() if r.created_at else "",
            "student_identifier": student_id,
            "assignment_title": asg_title,
            "suggested_score": r.suggested_score,
            "max_score": r.max_score,
            "percentage": r.percentage,
            "teacher_status": r.teacher_status,
            "teacher_approved_score": r.teacher_approved_score,
            "is_demo": bool(r.is_demo)
        })

    return {
        "total_evaluations": total_evals,
        "total_submissions": total_submissions,
        "total_assignments": total_assignments,
        "pending_reviews": pending_reviews,
        "approved_evaluations": approved_evals,
        "rejected_evaluations": rejected_evals,
        "average_score": avg_score,
        "score_distribution": score_dist,
        "recent_evaluations": recent_list
    }
