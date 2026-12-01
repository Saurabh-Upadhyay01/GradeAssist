from typing import Dict, Any
from backend.workflow.state import GradingWorkflowState
from backend.agents.prompts import SUBMISSION_ANALYZER_SYSTEM_PROMPT
from backend.agents.llm_client import invoke_llm_json
from backend.utils.validators import validate_python_code_statically

def submission_analyzer_node(state: GradingWorkflowState) -> Dict[str, Any]:
    content = state.get("raw_submission_content", "").strip()
    sub_type = state.get("submission_type", "written")
    instructions = state.get("assignment_instructions", "")
    is_demo = state.get("is_demo", False)
    api_key = state.get("groq_api_key", "")
    model_name = state.get("model_name", "llama-3.3-70b-versatile")

    static_meta = {}
    if sub_type == "python":
        static_meta = validate_python_code_statically(content)

    if is_demo or not api_key:
        word_count = len(content.split())
        summary = (
            f"The student submission contains {word_count} words addressing the assignment prompt. "
            f"It covers the primary requirements, demonstrates conceptual flow, and includes illustrative points."
        )
        if sub_type == "python":
            funcs = static_meta.get("functions", ["get_fibonacci", "generate_sequence"])
            classes = static_meta.get("classes", ["FibonacciAnalyzer"])
            summary = (
                f"Python submission with {static_meta.get('line_count', 30)} lines. "
                f"Contains classes: {classes}, functions: {funcs}. Clean syntax and modular design."
            )

        analysis_result = {
            "submission_type": sub_type,
            "word_or_line_count": word_count if sub_type == "written" else static_meta.get("line_count", 0),
            "summary": summary,
            "key_components": [
                "Problem definition and background",
                "Core methodology / logical implementation",
                "Supporting analysis and conclusions"
            ] if sub_type == "written" else [
                "Class definition with state caching",
                "Recursive sequence computation logic",
                "Summary statistics calculation method"
            ],
            "technical_details": {
                "functions_found": static_meta.get("functions", []),
                "classes_found": static_meta.get("classes", []),
                "libraries_imported": static_meta.get("imports", [])
            },
            "is_empty_or_unreadable": len(content) < 10,
            "missing_or_unclear_sections": [] if len(content) >= 50 else ["Submission is unusually brief."]
        }
    else:
        user_prompt = f"""
Assignment Instructions:
{instructions}

Submission Type: {sub_type}

Student Submission Content:
\"\"\"
{content}
\"\"\"

Static Code Analysis Metadata (if Python):
{static_meta}

Analyze the submission according to your instructions and return pure JSON.
"""
        analysis_result = invoke_llm_json(
            system_prompt=SUBMISSION_ANALYZER_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            api_key=api_key,
            model_name=model_name
        )

    log_entry = {
        "agent": "Submission Analyzer",
        "status": "completed",
        "message": f"Successfully parsed {analysis_result.get('submission_type', 'written')} submission ({analysis_result.get('word_or_line_count', 0)} units)."
    }

    current_logs = list(state.get("agent_logs", []))
    current_logs.append(log_entry)

    return {
        "submission_analysis": analysis_result,
        "current_step": "Rubric Analyzer",
        "agent_logs": current_logs
    }
