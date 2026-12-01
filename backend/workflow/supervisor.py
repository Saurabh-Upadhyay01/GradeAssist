from typing import Dict, Any, List, Optional, Callable
from sqlalchemy.orm import Session
from backend.workflow.graph import grading_graph
from backend.workflow.state import GradingWorkflowState
from backend.database.operations import create_evaluation

AGENT_STEPS = [
    ("submission_analyzer", "Analyzing Submission & Extracting Components"),
    ("rubric_analyzer", "Analyzing Rubric & Setting Expectations"),
    ("grading_agent", "Evaluating Against Criteria & Citing Evidence"),
    ("feedback_agent", "Generating Constructive Student Feedback"),
    ("consistency_agent", "Auditing Mathematical Consistency & Alignment"),
    ("integrity_agent", "Conducting Academic Integrity Screening"),
    ("verifier_agent", "Final Verification & Report Compilation")
]

def run_grading_workflow(
    db: Session,
    raw_content: str,
    submission_type: str,
    rubric_criteria: List[Dict[str, Any]],
    assignment_id: Optional[str] = None,
    submission_id: Optional[str] = None,
    rubric_id: Optional[str] = None,
    student_identifier: str = "Anonymous Student",
    assignment_title: str = "Standard Assignment",
    assignment_instructions: str = "",
    model_name: str = "llama-3.3-70b-versatile",
    groq_api_key: str = "",
    is_demo: bool = False,
    progress_callback: Optional[Callable[[int, int, str, str], None]] = None
) -> Dict[str, Any]:
    initial_state: GradingWorkflowState = {
        "assignment_id": assignment_id,
        "submission_id": submission_id or "sub_pending",
        "rubric_id": rubric_id or "rub_pending",
        "student_identifier": student_identifier,
        "assignment_title": assignment_title,
        "assignment_instructions": assignment_instructions,
        "submission_type": submission_type,
        "raw_submission_content": raw_content,
        "rubric_criteria": rubric_criteria,
        "is_demo": is_demo,
        "model_name": model_name,
        "groq_api_key": groq_api_key,
        "current_step": "Starting",
        "errors": [],
        "agent_logs": []
    }

    try:
        current_state = dict(initial_state)
        total_steps = len(AGENT_STEPS)

        step_idx = 0
        for output in grading_graph.stream(initial_state):
            for node_name, node_update in output.items():
                current_state.update(node_update)
                step_idx += 1
                human_label = next((label for n, label in AGENT_STEPS if n == node_name), node_name)
                if progress_callback:
                    progress_callback(step_idx, total_steps, node_name, human_label)

        grading_res = current_state.get("grading_results", {})
        feedback_res = current_state.get("feedback_results", {})
        consistency_res = current_state.get("consistency_results", {})
        integrity_res = current_state.get("integrity_results", {})
        verifier_res = current_state.get("verification_results", {})

        suggested_score = float(grading_res.get("suggested_total_score", 0.0))
        max_score = float(grading_res.get("max_total_score", 100.0))
        percentage = float(grading_res.get("score_percentage", 0.0))

        db_criterion_scores = []
        crit_evals = grading_res.get("criterion_evaluations", [])
        
        for idx, ce in enumerate(crit_evals):
            crit_id = rubric_criteria[idx].get("id") if idx < len(rubric_criteria) else None
            db_criterion_scores.append({
                "criterion_id": crit_id,
                "criterion_name": ce.get("criterion_name", f"Criterion {idx+1}"),
                "max_marks": float(ce.get("max_marks", 10.0)),
                "ai_suggested_marks": float(ce.get("suggested_marks", 0.0)),
                "justification": ce.get("justification", ""),
                "evidence": ce.get("evidence", "")
            })

        saved_eval = None
        if submission_id and rubric_id:
            saved_eval = create_evaluation(
                db=db,
                assignment_id=assignment_id,
                submission_id=submission_id,
                rubric_id=rubric_id,
                suggested_score=suggested_score,
                max_score=max_score,
                percentage=percentage,
                criterion_scores_data=db_criterion_scores,
                ai_overall_feedback=feedback_res.get("overall_feedback", ""),
                ai_strengths=feedback_res.get("strengths", []),
                ai_improvements=feedback_res.get("areas_for_improvement", []),
                ai_recommendations=feedback_res.get("actionable_recommendations", []),
                consistency_status=consistency_res.get("consistency_status", "verified"),
                consistency_notes=consistency_res,
                integrity_status=integrity_res.get("integrity_status", "clear"),
                integrity_notes=integrity_res,
                verification_status=verifier_res.get("verification_status", "verified"),
                verification_notes=verifier_res,
                raw_agent_outputs=current_state.get("final_report", {}),
                is_demo=is_demo,
                model_used=model_name
            )

        return {
            "success": True,
            "evaluation_id": saved_eval.id if saved_eval else None,
            "state": current_state,
            "error": None
        }

    except Exception as e:
        return {
            "success": False,
            "evaluation_id": None,
            "state": current_state if 'current_state' in locals() else initial_state,
            "error": str(e)
        }
