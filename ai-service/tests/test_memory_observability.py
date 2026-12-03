import pytest
from app.memory.conversation import ConversationMemory
from app.observability.logging import StructuredAuditLogger
from app.observability.metrics import (
    record_chat_metrics,
    AI_REQUESTS_TOTAL,
    AI_LLM_CALLS_TOTAL,
    AI_TOOL_EXECUTIONS_TOTAL,
)

def test_conversation_memory_fallback():
    memory = ConversationMemory(redis_url="redis://localhost:9999/9")  # Unreachable port
    conv_id = "test_conv_mem_123"

    memory.add_message(conv_id, "user", "Hello there")
    memory.add_message(conv_id, "assistant", "Hello! How can I help?")

    session = memory.get_session(conv_id)
    assert len(session["messages"]) == 2
    assert session["messages"][0]["content"] == "Hello there"
    assert session["messages"][1]["content"] == "Hello! How can I help?"

    memory.clear_session(conv_id)
    cleared = memory.get_session(conv_id)
    assert len(cleared["messages"]) == 0

def test_structured_audit_logger():
    fake_state = {
        "user": {"id": 99, "email": "test@smartpark.com", "role": "DRIVER"},
        "intent": "CANCEL_BOOKING",
        "confidence": 0.95,
        "risk_level": "HIGH",
        "pre_flight_authorized": True,
        "requires_confirmation": True,
        "confirmation_state": "CONFIRMED",
        "tool_name": "cancel_booking",
        "tool_completed": True,
        "rag_completed": True,
        "citations": ["Cancellation Refund Policy"],
        "llm_call_count": 2,
        "llm_calls": [
            {"purpose": "planning", "model": "gpt-5.4-mini", "totalTokens": 150},
            {"purpose": "synthesis", "model": "gpt-5.4-mini", "totalTokens": 200},
        ],
        "escalated": False,
    }

    record = StructuredAuditLogger.log_agent_interaction(fake_state, total_latency_ms=250, conversation_id="conv_audit_1")
    assert record["userId"] == 99
    assert record["intent"] == "CANCEL_BOOKING"
    assert record["riskLevel"] == "HIGH"
    assert record["totalTokens"] == 350
    assert record["totalLatencyMs"] == 250
    assert record["guardrailPassed"] is True
    assert record["toolCompleted"] is True

def test_prometheus_metrics_recording():
    fake_state = {
        "user": {"id": 1, "role": "DRIVER"},
        "intent": "POLICY_QUERY",
        "llm_calls": [
            {"purpose": "planning", "model": "gpt-5.4-mini", "inputTokens": 100, "outputTokens": 30, "totalTokens": 130}
        ],
        "tool_name": "get_wallet_balance",
        "tool_completed": True,
        "pre_flight_authorized": True,
        "rag_completed": True,
        "retrieved_docs": [{"category": "cancellation_refund"}],
    }

    # Should execute without errors and increment counters
    record_chat_metrics(fake_state, total_latency_seconds=0.15, status="success")
