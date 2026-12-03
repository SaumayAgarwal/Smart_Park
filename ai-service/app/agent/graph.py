from langgraph.graph import StateGraph, END
from app.agent.state import AgentState
from app.agent.nodes import (
    load_context_node,
    planner_node,
    rag_retriever_node,
    guardrail_node,
    tool_executor_node,
    result_validator_node,
    responder_node,
    audit_logger_node,
)

def create_agent_graph():
    """
    Constructs and compiles the deterministic LangGraph state machine for SmartPark AI Operations & Support Agent.
    """
    workflow = StateGraph(AgentState)

    # 1. Add Graph Nodes
    workflow.add_node("load_context", load_context_node)
    workflow.add_node("planner", planner_node)
    workflow.add_node("rag_retriever", rag_retriever_node)
    workflow.add_node("guardrails", guardrail_node)
    workflow.add_node("tool_executor", tool_executor_node)
    workflow.add_node("result_validator", result_validator_node)
    workflow.add_node("responder", responder_node)
    workflow.add_node("audit_logger", audit_logger_node)

    # 2. Add Entry & Context Edges
    workflow.set_entry_point("load_context")
    workflow.add_edge("load_context", "planner")

    # 3. Routing from Planner
    def route_after_planner(state: AgentState) -> str:
        # Check iteration guard to prevent runaway loops
        if state.get("iteration_count", 0) > state.get("max_iterations", 5):
            return "responder"

        if state.get("requires_rag") and not state.get("rag_completed"):
            return "rag_retriever"

        if state.get("requires_tool") and not state.get("tool_completed"):
            return "guardrails"

        return "responder"

    workflow.add_conditional_edges(
        "planner",
        route_after_planner,
        {
            "rag_retriever": "rag_retriever",
            "guardrails": "guardrails",
            "responder": "responder",
        }
    )

    # 4. RAG routing: proceed to guardrails if a tool is also required, otherwise go straight to responder
    def route_after_rag(state: AgentState) -> str:
        if state.get("requires_tool") and not state.get("tool_completed"):
            return "guardrails"
        return "responder"

    workflow.add_conditional_edges(
        "rag_retriever",
        route_after_rag,
        {
            "guardrails": "guardrails",
            "responder": "responder",
        }
    )

    # 5. Routing from Guardrails (Confirmation Gate)
    def route_after_guardrails(state: AgentState) -> str:
        if not state.get("pre_flight_authorized", True):
            return "responder"

        if not state.get("requires_tool", True) or state.get("confirmation_state") == "FAILED":
            return "responder"

        if state.get("requires_confirmation") and state.get("confirmation_state") != "CONFIRMED":
            return "responder"  # Pause to request explicit confirmation

        return "tool_executor"

    workflow.add_conditional_edges(
        "guardrails",
        route_after_guardrails,
        {
            "responder": "responder",
            "tool_executor": "tool_executor",
        }
    )

    # 6. Tool execution -> Result Validation -> Responder (avoid redundant planner pass)
    workflow.add_edge("tool_executor", "result_validator")
    workflow.add_edge("result_validator", "responder")

    # 7. Final Response & Audit
    workflow.add_edge("responder", "audit_logger")
    workflow.add_edge("audit_logger", END)

    return workflow.compile()

# Singleton compiled agent graph
agent_graph = create_agent_graph()
