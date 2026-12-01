from typing import Dict, Any
from backend.workflow.state import GradingWorkflowState
from backend.agents.prompts import RUBRIC_ANALYZER_SYSTEM_PROMPT
from backend.agents.llm_client import invoke_llm_json

def rubric_analyzer_node(state: GradingWorkflowState) -> Dict[str, Any]:
    criteria = state.get("rubric_criteria", [])
    instructions = state.get("assignment_instructions", "")
    is_demo = state.get("is_demo", False)
    api_key = state.get("groq_api_key", "")
    model_name = state.get("model_name", "llama-3.3-70b-versatile")

    total_marks = sum(float(c.get("max_marks", 0.0)) for c in criteria)

    if is_demo or not api_key:
        parsed_criteria = []
        for c in criteria:
            name = c.get("criterion_name", "Criterion")
            max_m = float(c.get("max_marks", 10.0))
            parsed_criteria.append({
                "criterion_name": name,
                "max_marks": max_m,
                "strong_expectation": f"Flawless and thorough demonstration of {name.lower()}, supported by concrete evidence.",
                "partial_expectation": f"Adequate coverage of {name.lower()} with minor omissions or minor inconsistencies.",
                "poor_expectation": f"Superficial or absent execution of {name.lower()}."
            })

        analysis_result = {
            "total_marks": total_marks,
            "criteria_count": len(criteria),
            "parsed_criteria": parsed_criteria,
            "validation_warnings": [] if total_marks > 0 else ["Total rubric marks are zero."],
            "is_rubric_valid": total_marks > 0 and len(criteria) > 0
        }
    else:
        user_prompt = f"""
Assignment Context / Prompt:
{instructions}

Teacher Rubric Criteria:
{criteria}

Parse and validate this rubric according to your system prompt and return pure JSON.
"""
        analysis_result = invoke_llm_json(
            system_prompt=RUBRIC_ANALYZER_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            api_key=api_key,
            model_name=model_name
        )

    log_entry = {
        "agent": "Rubric Analyzer",
        "status": "completed",
        "message": f"Validated {len(criteria)} criteria summing to {total_marks:.1f} maximum marks."
    }

    current_logs = list(state.get("agent_logs", []))
    current_logs.append(log_entry)

    return {
        "rubric_analysis": analysis_result,
        "current_step": "Grading Agent",
        "agent_logs": current_logs
    }
