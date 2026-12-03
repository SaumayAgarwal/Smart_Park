import time
from prometheus_client import Counter, Histogram, Gauge

# Request Level Metrics
AI_REQUESTS_TOTAL = Counter(
    "ai_requests_total",
    "Total AI Agent requests processed",
    ["status", "intent", "role"]
)

AI_LATENCY_SECONDS = Histogram(
    "ai_latency_seconds",
    "End-to-end AI request latency in seconds",
    ["intent"],
    buckets=(0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0)
)

# LLM Invocation & Token Metrics
AI_LLM_CALLS_TOTAL = Counter(
    "ai_llm_calls_total",
    "Total LLM invocations executed by the agent",
    ["purpose", "model"]
)

AI_LLM_TOKENS_TOTAL = Counter(
    "ai_llm_tokens_total",
    "Total token consumption across agent invocations",
    ["token_type", "model"]
)

# Tool Execution Metrics
AI_TOOL_EXECUTIONS_TOTAL = Counter(
    "ai_tool_executions_total",
    "Total tool executions through SmartPark API",
    ["tool", "status"]
)

# Guardrail & Security Metrics
AI_GUARDRAIL_REJECTIONS_TOTAL = Counter(
    "ai_guardrail_rejections_total",
    "Total security guardrail and validation blocks",
    ["reason"]
)

AI_CONFIRMATION_EVENTS_TOTAL = Counter(
    "ai_confirmation_events_total",
    "Total Human-In-The-Loop confirmation events",
    ["action", "result"]
)

# RAG Knowledge Metrics
AI_RAG_RETRIEVALS_TOTAL = Counter(
    "ai_rag_retrievals_total",
    "Total policy knowledge base retrieval operations",
    ["category"]
)

def record_chat_metrics(state: dict, total_latency_seconds: float, status: str = "success"):
    """Helper utility to increment all telemetry instruments based on AgentState."""
    intent = state.get("intent", "UNKNOWN")
    user = state.get("user", {})
    role = user.get("role", "DRIVER")

    AI_REQUESTS_TOTAL.labels(status=status, intent=intent, role=role).inc()
    AI_LATENCY_SECONDS.labels(intent=intent).observe(total_latency_seconds)

    # Record LLM calls
    for call in state.get("llm_calls", []):
        from app.config import settings
        model = call.get("model", settings.get_active_model_name())
        purpose = call.get("purpose", "general")
        AI_LLM_CALLS_TOTAL.labels(purpose=purpose, model=model).inc()
        AI_LLM_TOKENS_TOTAL.labels(token_type="input", model=model).inc(call.get("inputTokens", 0))
        AI_LLM_TOKENS_TOTAL.labels(token_type="output", model=model).inc(call.get("outputTokens", 0))

    # Record Tools
    if state.get("tool_name"):
        tool_status = "success" if state.get("tool_completed") else "error"
        AI_TOOL_EXECUTIONS_TOTAL.labels(tool=state.get("tool_name"), status=tool_status).inc()

    # Record Guardrails
    if not state.get("pre_flight_authorized", True):
        AI_GUARDRAIL_REJECTIONS_TOTAL.labels(reason="unauthorized_role_or_resource").inc()

    # Record Confirmations
    if state.get("confirmation_state") in ["PENDING_CONFIRMATION", "CONFIRMED", "FAILED"]:
        action = state.get("tool_name", "mutation")
        AI_CONFIRMATION_EVENTS_TOTAL.labels(action=action, result=state.get("confirmation_state")).inc()

    # Record RAG
    if state.get("rag_completed"):
        for doc in state.get("retrieved_docs", []):
            cat = doc.get("category", "general")
            AI_RAG_RETRIEVALS_TOTAL.labels(category=cat).inc()
