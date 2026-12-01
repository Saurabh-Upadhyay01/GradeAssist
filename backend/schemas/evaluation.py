from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from backend.schemas.rubric import CriterionCreate

class EvaluationCreateRequest(BaseModel):
    assignment_title: str = Field(..., min_length=1)
    assignment_instructions: Optional[str] = ""
    assignment_type: str = Field("written", pattern="^(written|python)$")
    student_identifier: Optional[str] = "Anonymous Student"
    raw_content: str = Field(..., min_length=5)
    file_name: Optional[str] = None
    rubric_name: Optional[str] = "Assignment Rubric"
    rubric_criteria: List[CriterionCreate] = Field(..., min_length=1)
    model_name: Optional[str] = "llama-3.3-70b-versatile"
    is_demo: Optional[bool] = False

class CriterionScoreResponse(BaseModel):
    id: str
    criterion_id: Optional[str]
    criterion_name: str
    max_marks: float
    ai_suggested_marks: float
    teacher_approved_marks: Optional[float]
    justification: Optional[str]
    evidence: Optional[str]

    class Config:
        from_attributes = True

class EvaluationDetailResponse(BaseModel):
    id: str
    assignment_id: Optional[str]
    submission_id: str
    rubric_id: str
    student_identifier: str
    assignment_title: str
    assignment_type: str
    raw_submission_content: str
    file_name: Optional[str]
    suggested_score: float
    max_score: float
    percentage: float
    ai_overall_feedback: Optional[str]
    ai_strengths: List[str]
    ai_improvements: List[str]
    ai_recommendations: List[str]
    consistency_status: str
    consistency_notes: Dict[str, Any]
    integrity_status: str
    integrity_notes: Dict[str, Any]
    verification_status: str
    verification_notes: Dict[str, Any]
    teacher_status: str
    teacher_approved_score: Optional[float]
    teacher_notes: Optional[str]
    is_demo: bool
    model_used: str
    created_at: str
    criterion_scores: List[CriterionScoreResponse]

    class Config:
        from_attributes = True
