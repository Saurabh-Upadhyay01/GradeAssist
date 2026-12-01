import datetime
from sqlalchemy import Column, String, Float, Integer, Text, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class Assignment(Base):
    __tablename__ = "assignments"

    id = Column(String(32), primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    instructions = Column(Text, nullable=True)
    assignment_type = Column(String(32), default="written", nullable=False)
    total_marks = Column(Float, default=100.0, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    rubrics = relationship("Rubric", back_populates="assignment", cascade="all, delete-orphan")
    submissions = relationship("Submission", back_populates="assignment")
    evaluations = relationship("Evaluation", back_populates="assignment")

class Rubric(Base):
    __tablename__ = "rubrics"

    id = Column(String(32), primary_key=True, index=True)
    assignment_id = Column(String(32), ForeignKey("assignments.id", ondelete="CASCADE"), nullable=True)
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    assignment = relationship("Assignment", back_populates="rubrics")
    criteria = relationship("RubricCriterion", back_populates="rubric", cascade="all, delete-orphan", order_by="RubricCriterion.order_index")
    evaluations = relationship("Evaluation", back_populates="rubric")

class RubricCriterion(Base):
    __tablename__ = "rubric_criteria"

    id = Column(String(32), primary_key=True, index=True)
    rubric_id = Column(String(32), ForeignKey("rubrics.id", ondelete="CASCADE"), nullable=False)
    criterion_name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    max_marks = Column(Float, nullable=False)
    order_index = Column(Integer, default=0)

    rubric = relationship("Rubric", back_populates="criteria")

class Submission(Base):
    __tablename__ = "submissions"

    id = Column(String(32), primary_key=True, index=True)
    assignment_id = Column(String(32), ForeignKey("assignments.id", ondelete="SET NULL"), nullable=True)
    student_identifier = Column(String(128), default="Anonymous Student")
    submission_type = Column(String(32), default="written")
    raw_content = Column(Text, nullable=False)
    file_name = Column(String(255), nullable=True)
    word_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    assignment = relationship("Assignment", back_populates="submissions")
    evaluations = relationship("Evaluation", back_populates="submission", cascade="all, delete-orphan")

class Evaluation(Base):
    __tablename__ = "evaluations"

    id = Column(String(32), primary_key=True, index=True)
    assignment_id = Column(String(32), ForeignKey("assignments.id", ondelete="SET NULL"), nullable=True)
    submission_id = Column(String(32), ForeignKey("submissions.id", ondelete="CASCADE"), nullable=False)
    rubric_id = Column(String(32), ForeignKey("rubrics.id", ondelete="CASCADE"), nullable=False)
    
    suggested_score = Column(Float, nullable=False)
    max_score = Column(Float, nullable=False)
    percentage = Column(Float, nullable=False)
    
    ai_overall_feedback = Column(Text, nullable=True)
    ai_strengths_json = Column(Text, default="[]")
    ai_improvements_json = Column(Text, default="[]")
    ai_recommendations_json = Column(Text, default="[]")
    
    consistency_status = Column(String(64), default="verified")
    consistency_notes_json = Column(Text, default="{}")
    
    integrity_status = Column(String(64), default="clear")
    integrity_notes_json = Column(Text, default="{}")
    
    verification_status = Column(String(64), default="verified")
    verification_notes_json = Column(Text, default="{}")
    
    teacher_status = Column(String(32), default="pending_review", nullable=False) # pending_review, approved, rejected
    teacher_approved_score = Column(Float, nullable=True)
    teacher_notes = Column(Text, nullable=True)
    
    raw_agent_outputs_json = Column(Text, default="{}")
    is_demo = Column(Integer, default=0)
    model_used = Column(String(128), default="llama-3.3-70b-versatile")
    
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    assignment = relationship("Assignment", back_populates="evaluations")
    submission = relationship("Submission", back_populates="evaluations")
    rubric = relationship("Rubric", back_populates="evaluations")
    criterion_scores = relationship("EvaluationCriterionScore", back_populates="evaluation", cascade="all, delete-orphan")

class EvaluationCriterionScore(Base):
    __tablename__ = "evaluation_criterion_scores"

    id = Column(String(32), primary_key=True, index=True)
    evaluation_id = Column(String(32), ForeignKey("evaluations.id", ondelete="CASCADE"), nullable=False)
    criterion_id = Column(String(32), nullable=True)
    criterion_name = Column(String(255), nullable=False)
    max_marks = Column(Float, nullable=False)
    ai_suggested_marks = Column(Float, nullable=False)
    teacher_approved_marks = Column(Float, nullable=True)
    justification = Column(Text, nullable=True)
    evidence = Column(Text, nullable=True)

    evaluation = relationship("Evaluation", back_populates="criterion_scores")
