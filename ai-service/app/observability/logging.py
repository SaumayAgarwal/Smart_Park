import json
import logging
import time
from typing import Dict, Any, Optional

audit_logger = logging.getLogger("smartpark-audit")
audit_logger.setLevel(logging.INFO)

class StructuredAuditLogger:
    """
    Emits structured, auditable JSON telemetry for AI Agent decisions, tool invocations, and guardrails.
    """
    @classmethod
    def log_agent_interaction(
        cls,
        state: Dict[str, Any],
        total_latency_ms: int,
        conversation_id: Optional[str] = None
    ) -> Dict[str, Any]:
        user = state.get("user", {})
        llm_calls = state.get("llm_calls", [])
        total_tokens = sum(c.get("totalTokens", 0) for c in llm_calls)

        audit_record = {
            "timestamp": time.time(),
            "conversationId": conversation_id or state.get("conversation_id"),
            "userId": user.get("id"),
            "userRole": user.get("role", "DRIVER"),
            "intent": state.get("intent", "UNKNOWN"),
            "confidence": state.get("confidence", 0.0),
            "riskLevel": state.get("risk_level", "LOW"),
            "guardrailPassed": state.get("pre_flight_authorized", True),
            "requiresConfirmation": state.get("requires_confirmation", False),
            "confirmationState": state.get("confirmation_state", "NONE"),
            "toolName": state.get("tool_name"),
            "toolCompleted": state.get("tool_completed", False),
            "ragUsed": state.get("rag_completed", False),
            "citations": state.get("citations", []),
            "llmCallCount": state.get("llm_call_count", len(llm_calls)),
            "totalTokens": total_tokens,
            "totalLatencyMs": total_latency_ms,
            "escalated": state.get("escalated", False),
        }

        audit_logger.info(json.dumps(audit_record))
        return audit_record
