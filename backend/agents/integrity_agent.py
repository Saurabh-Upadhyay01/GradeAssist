from typing import Dict, Any
from backend.workflow.state import GradingWorkflowState
from backend.agents.prompts import INTEGRITY_AGENT_SYSTEM_PROMPT
from backend.agents.llm_client import invoke_llm_json

def integrity_agent_node(state: GradingWorkflowState) -> Dict[str, Any]:
    content = state.get("raw_submission_content", "")
    sub_type = state.get("submission_type", "written")
    is_demo = state.get("is_demo", False)
    api_key = state.get("groq_api_key", "")
    model_name = state.get("model_name", "llama-3.3-70b-versatile")

    if is_demo or not api_key:
        integrity_result = {
            "integrity_status": "clear",
            "review_priority": "low",
            "potential_indicators": [
                "Standard academic phrasing observed without anomalous syntax",
                "Submission exhibits organic structure tailored to the specific assignment instructions"
            ],
            "observable_evidence": [
                "Writing demonstrates consistent voice and vocabulary complexity throughout",
                "Code demonstrates coherent naming conventions and idiomatic Python structure"
            ],
            "limitations_explanation": (
                "Similarity verification is limited because no cross-student submission corpus or external database "
                "was queried. Automated heuristics cannot establish academic integrity violations. The instructor "
                "must exercise professional discernment."
            ),
            "teacher_guidance": "No immediate integrity flags detected. Normal routine teacher review is recommended."
        }
    else:
        user_prompt = f"""
Submission Type: {sub_type}

Student Submission Content:
\"\"\"
{content}
\"\"\"

Conduct a preliminary, cautious academic integrity review according to your system prompt and return pure JSON.
Remember: NEVER make definitive accusations of plagiarism or AI cheating.
"""
        integrity_result = invoke_llm_json(
            system_prompt=INTEGRITY_AGENT_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            api_key=api_key,
            model_name=model_name
        )

    log_entry = {
        "agent": "Integrity Review Agent",
        "status": "completed",
        "message": f"Integrity screening finished with status: {integrity_result.get('integrity_status', 'clear')} (Priority: {integrity_result.get('review_priority', 'low')})."
    }

    current_logs = list(state.get("agent_logs", []))
    current_logs.append(log_entry)

    return {
        "integrity_results": integrity_result,
        "current_step": "Verifier Agent",
        "agent_logs": current_logs
    }
