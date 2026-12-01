from typing import Dict, Any
from backend.workflow.state import GradingWorkflowState
from backend.agents.prompts import GRADING_AGENT_SYSTEM_PROMPT
from backend.agents.llm_client import invoke_llm_json

def grading_agent_node(state: GradingWorkflowState) -> Dict[str, Any]:
    content = state.get("raw_submission_content", "")
    sub_analysis = state.get("submission_analysis", {})
    rub_analysis = state.get("rubric_analysis", {})
    criteria = state.get("rubric_criteria", [])
    is_demo = state.get("is_demo", False)
    api_key = state.get("groq_api_key", "")
    model_name = state.get("model_name", "llama-3.3-70b-versatile")

    if is_demo or not api_key:
        evaluations = []
        total_suggested = 0.0
        total_max = 0.0

        sample_quotes = [
            "minimizing total aggregate harm... utilitarian calculus demands the sacrifice",
            "deontological ethics, grounded in Kantian imperatives, posits that individuals possess inherent dignity",
            "self._memo[n] = self.get_fibonacci(n - 1) + self.get_fibonacci(n - 2)",
            "if not isinstance(n, int): raise TypeError"
        ]

        for idx, c in enumerate(criteria):
            max_m = float(c.get("max_marks", 10.0))
            score_factor = 0.88 if (idx % 2 == 0) else 0.92
            suggested = round(max_m * score_factor, 1)
            total_suggested += suggested
            total_max += max_m

            quote = sample_quotes[idx % len(sample_quotes)] if len(content) > 30 else "Demonstrated in submission text."

            evaluations.append({
                "criterion_name": c.get("criterion_name", f"Criterion {idx+1}"),
                "max_marks": max_m,
                "suggested_marks": suggested,
                "justification": f"Demonstrates high competence in {c.get('criterion_name')}. Logical reasoning is clear with minimal minor omissions.",
                "evidence": quote
            })

        pct = (total_suggested / total_max * 100) if total_max > 0 else 0.0
        grading_result = {
            "criterion_evaluations": evaluations,
            "suggested_total_score": round(total_suggested, 1),
            "max_total_score": round(total_max, 1),
            "score_percentage": round(pct, 1)
        }
    else:
        user_prompt = f"""
Student Submission:
\"\"\"
{content}
\"\"\"

Submission Analyzer Summary:
{sub_analysis.get('summary', '')}

Rubric Criteria:
{rub_analysis.get('parsed_criteria', criteria)}

Evaluate the student submission strictly against each criterion and return pure JSON.
"""
        grading_result = invoke_llm_json(
            system_prompt=GRADING_AGENT_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            api_key=api_key,
            model_name=model_name
        )

    log_entry = {
        "agent": "Grading Agent",
        "status": "completed",
        "message": f"Awarded {grading_result.get('suggested_total_score', 0)} / {grading_result.get('max_total_score', 0)} ({grading_result.get('score_percentage', 0)}%)."
    }

    current_logs = list(state.get("agent_logs", []))
    current_logs.append(log_entry)

    return {
        "grading_results": grading_result,
        "current_step": "Feedback Agent",
        "agent_logs": current_logs
    }
