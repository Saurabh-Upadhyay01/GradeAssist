from pydantic import BaseModel, Field
from typing import List, Optional

class CriterionBase(BaseModel):
    criterion_name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = ""
    max_marks: float = Field(..., gt=0)

class CriterionCreate(CriterionBase):
    pass

class CriterionResponse(CriterionBase):
    id: str
    order_index: int

    class Config:
        from_attributes = True

class RubricCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    assignment_id: Optional[str] = None
    criteria: List[CriterionCreate] = Field(..., min_length=1)

class RubricResponse(BaseModel):
    id: str
    name: str
    assignment_id: Optional[str]
    criteria: List[CriterionResponse]

    class Config:
        from_attributes = True
