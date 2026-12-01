from langgraph.graph import StateGraph, START, END
from backend.workflow.state import GradingWorkflowState

from backend.agents.submission_analyzer import submission_analyzer_node
from backend.agents.rubric_analyzer import rubric_analyzer_node
from backend.agents.grading_agent import grading_agent_node
from backend.agents.feedback_agent import feedback_agent_node
from backend.agents.consistency_agent import consistency_agent_node
from backend.agents.integrity_agent import integrity_agent_node
from backend.agents.verifier_agent import verifier_agent_node

def build_grading_graph():
    builder = StateGraph(GradingWorkflowState)

    builder.add_node("submission_analyzer", submission_analyzer_node)
    builder.add_node("rubric_analyzer", rubric_analyzer_node)
    builder.add_node("grading_agent", grading_agent_node)
    builder.add_node("feedback_agent", feedback_agent_node)
    builder.add_node("consistency_agent", consistency_agent_node)
    builder.add_node("integrity_agent", integrity_agent_node)
    builder.add_node("verifier_agent", verifier_agent_node)

    builder.add_edge(START, "submission_analyzer")
    builder.add_edge("submission_analyzer", "rubric_analyzer")
    builder.add_edge("rubric_analyzer", "grading_agent")
    builder.add_edge("grading_agent", "feedback_agent")
    builder.add_edge("feedback_agent", "consistency_agent")
    builder.add_edge("consistency_agent", "integrity_agent")
    builder.add_edge("integrity_agent", "verifier_agent")
    builder.add_edge("verifier_agent", END)

    return builder.compile()

grading_graph = build_grading_graph()
