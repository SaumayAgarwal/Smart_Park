from typing import TypedDict, Optional, List, Dict, Any

class LLMCallMetadata(TypedDict, total=False):
    callNumber: int
    purpose: str
    model: str
    latencyMs: int
    inputTokens: int
    outputTokens: int
    totalTokens: int

class RetrievedDoc(TypedDict, total=False):
    content: str
    source: str
    score: float

class AgentState(TypedDict, total=False):
    # User & Request Context
    messages: List[Dict[str, str]]
    user: Dict[str, Any]
    authorization: Optional[str]
    conversation_id: str
    confirmation_action: Optional[str]

    # Planning & Intent
    intent: str
    confidence: float
    reasoning_summary: Optional[str]

    # RAG State
    requires_rag: bool
    rag_query: Optional[str]
    rag_completed: bool
    retrieved_docs: List[RetrievedDoc]

    # Tool Execution State
    requires_tool: bool
    tool_name: Optional[str]
    tool_args: Optional[Dict[str, Any]]
    tool_completed: bool
    tool_result: Optional[Dict[str, Any]]
    tool_error: Optional[str]

    # Guardrails & Confirmation State
    risk_level: str  # LOW, MEDIUM, HIGH
    requires_confirmation: bool
    confirmation_state: str  # NONE, PENDING_CONFIRMATION, CONFIRMED, EXECUTING, COMPLETED, FAILED, EXPIRED
    confirmation_context: Optional[Dict[str, Any]]
    pre_flight_authorized: bool

    # Execution Bounds & Telemetry
    iteration_count: int
    max_iterations: int
    llm_failed: bool
    llm_call_count: int
    llm_calls: List[LLMCallMetadata]

    # Response & Outputs
    final_response: Optional[str]
    citations: List[str]
    escalated: bool
    ticket_id: Optional[int]
    error: Optional[str]
