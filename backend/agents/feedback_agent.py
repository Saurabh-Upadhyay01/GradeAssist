from typing import Dict, Any
from backend.workflow.state import GradingWorkflowState
from backend.agents.prompts import FEEDBACK_AGENT_SYSTEM_PROMPT
from backend.agents.llm_client import invoke_llm_json

def feedback_agent_node(state: GradingWorkflowState) -> Dict[str, Any]:
    content = state.get("raw_submission_content", "")
    grading = state.get("grading_results", {})
    sub_type = state.get("submission_type", "written")
    is_demo = state.get("is_demo", False)
    api_key = state.get("groq_api_key", "")
    model_name = state.get("model_name", "llama-3.3-70b-versatile")

    if is_demo or not api_key:
        if sub_type == "python":
            feedback_result = {
                "overall_feedback": (
                    "Excellent technical submission. Your implementation is structured cleanly with strong object-oriented "
                    "encapsulation and effective memoization to guarantee optimal algorithmic runtime. The code is readable, "
                    "well-documented, and includes proper input parameter validation."
                ),
                "strengths": [
                    "Effective use of a dictionary memoization cache to prevent exponential recursion in get_fibonacci",
                    "Robust defensive programming with explicit TypeError and ValueError checks for invalid inputs",
                    "Clean PEP 8 compliance and descriptive docstrings throughout all methods"
                ],
                "areas_for_improvement": [
                    "Consider utilizing Python's built-in functools.lru_cache for even more concise caching syntax",
                    "Expand edge-case testing for extremely large integers that could cause recursion depth overflow"
                ],
                "actionable_recommendations": [
                    "Benchmark performance against sys.setrecursionlimit for deep sequences",
                    "Explore iterative sequence generators using the `yield` statement for memory efficiency"
                ]
            }
        else:
            feedback_result = {
                "overall_feedback": (
                    "This is a thoughtful and articulate submission that demonstrates a strong conceptual grasp of the "
                    "subject matter. You contrasted opposing perspectives clearly, and the structure of your arguments "
                    "flows logically from problem statement to policy recommendations."
                ),
                "strengths": [
                    "Clear distinction between consequentialist/utilitarian and deontological moral frameworks",
                    "Sophisticated academic vocabulary and coherent paragraph transitions",
                    "Compelling synthesis in the conclusion that moves beyond theoretical debate into pragmatic governance"
                ],
                "areas_for_improvement": [
                    "Include more empirical citations or specific policy whitepapers to substantiate industry claims",
                    "Elaborate further on hybrid ethical models (e.g., contractualism or virtue ethics) for added depth"
                ],
                "actionable_recommendations": [
                    "Incorporate peer-reviewed citations when citing foundational thought experiments",
                    "Add a brief subsection addressing algorithmic bias in computer vision systems"
                ]
            }
    else:
        user_prompt = f"""
Submission Type: {sub_type}

Student Submission:
\"\"\"
{content}
\"\"\"

Grading Agent Results:
{grading}

Generate personalized, constructive, student-facing feedback according to your system prompt and return pure JSON.
"""
        feedback_result = invoke_llm_json(
            system_prompt=FEEDBACK_AGENT_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            api_key=api_key,
            model_name=model_name
        )

    log_entry = {
        "agent": "Feedback Agent",
        "status": "completed",
        "message": "Synthesized comprehensive student feedback, strengths, and actionable suggestions."
    }

    current_logs = list(state.get("agent_logs", []))
    current_logs.append(log_entry)

    return {
        "feedback_results": feedback_result,
        "current_step": "Consistency Agent",
        "agent_logs": current_logs
    }
