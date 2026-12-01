from pydantic import BaseModel, Field
from typing import Dict, Optional

class TeacherReviewUpdateRequest(BaseModel):
    teacher_status: str = Field(..., pattern="^(pending_review|approved|rejected)$")
    teacher_approved_score: Optional[float] = Field(None, ge=0)
    teacher_notes: Optional[str] = ""
    criterion_approved_marks: Optional[Dict[str, float]] = None

class TeacherReviewResponse(BaseModel):
    success: bool
    message: str
    evaluation_id: str
    teacher_status: str
    teacher_approved_score: Optional[float]
    teacher_notes: Optional[str]
