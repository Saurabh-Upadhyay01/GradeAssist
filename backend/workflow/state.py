from typing import TypedDict, List, Dict, Any, Optional

class GradingWorkflowState(TypedDict, total=False):
    # Workflow Metadata & Configuration
    assignment_id: Optional[str]
    submission_id: Optional[str]
    rubric_id: Optional[str]
    student_identifier: str
    assignment_title: str
    assignment_instructions: str
    submission_type: str  # 'written' or 'python'
    raw_submission_content: str
    rubric_criteria: List[Dict[str, Any]]
    
    # Execution Flags
    is_demo: bool
    model_name: str
    groq_api_key: str
    current_step: str
    errors: List[str]
    agent_logs: List[Dict[str, str]]

    # Agent 1 Output: Submission Analyzer
    submission_analysis: Dict[str, Any]

    # Agent 2 Output: Rubric Analyzer
    rubric_analysis: Dict[str, Any]

    # Agent 3 Output: Grading Agent
    grading_results: Dict[str, Any]

    # Agent 4 Output: Feedback Agent
    feedback_results: Dict[str, Any]

    # Agent 5 Output: Consistency Agent
    consistency_results: Dict[str, Any]

    # Agent 6 Output: Integrity Review Agent
    integrity_results: Dict[str, Any]

    # Agent 7 Output: Verifier Agent
    verification_results: Dict[str, Any]

    # Final Combined Result
    final_report: Dict[str, Any]
