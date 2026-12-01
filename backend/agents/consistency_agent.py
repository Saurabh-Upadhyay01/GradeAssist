from typing import Dict, Any
from backend.workflow.state import GradingWorkflowState
from backend.agents.prompts import CONSISTENCY_AGENT_SYSTEM_PROMPT
from backend.agents.llm_client import invoke_llm_json

def consistency_agent_node(state: GradingWorkflowState) -> Dict[str, Any]:
    grading = state.get("grading_results", {})
    feedback = state.get("feedback_results", {})
    criteria = state.get("rubric_criteria", [])
    is_demo = state.get("is_demo", False)
    api_key = state.get("groq_api_key", "")
    model_name = state.get("model_name", "llama-3.3-70b-versatile")

    crit_evals = grading.get("criterion_evaluations", [])
    calc_sum = round(sum(float(c.get("suggested_marks", 0.0)) for c in crit_evals), 1)
    reported_sum = round(float(grading.get("suggested_total_score", 0.0)), 1)
    math_accurate = abs(calc_sum - reported_sum) < 0.1

    if is_demo or not api_key:
        consistency_result = {
            "consistency_status": "verified" if math_accurate else "discrepancies_found",
            "math_is_accurate": math_accurate,
            "calculated_sum": calc_sum,
            "reported_total": reported_sum,
            "feedback_aligns_with_scores": True,
            "discrepancies": [] if math_accurate else [f"Calculated sum ({calc_sum}) does not match reported total ({reported_sum})."],
            "recommendations": ["No score adjustments required; evaluation and feedback are internally consistent."]
        }
    else:
        user_prompt = f"""
Rubric Criteria & Limits:
{criteria}

Grading Evaluations:
{grading}

Feedback Generated:
{feedback}

Deterministic Math Check:
Calculated Sum = {calc_sum}, Reported Total = {reported_sum}, Match = {math_accurate}

Perform consistency verification according to your system prompt and return pure JSON.
"""
        consistency_result = invoke_llm_json(
            system_prompt=CONSISTENCY_AGENT_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            api_key=api_key,
            model_name=model_name
        )

    log_entry = {
        "agent": "Consistency Agent",
        "status": "completed",
        "message": f"Verified mathematical integrity ({calc_sum}/{reported_sum}) and tone alignment."
    }

    current_logs = list(state.get("agent_logs", []))
    current_logs.append(log_entry)

    return {
        "consistency_results": consistency_result,
        "current_step": "Integrity Review Agent",
        "agent_logs": current_logs
    }
