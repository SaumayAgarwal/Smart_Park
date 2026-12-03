import pytest
import asyncio
from app.agent.graph import agent_graph
from app.agent.state import AgentState

@pytest.mark.asyncio
async def test_agent_greeting_flow():
    state: AgentState = {
        "messages": [{"role": "user", "content": "Hello SmartPark"}],
        "user": {"id": 1, "name": "Vikram", "email": "driver@smartpark.com", "role": "DRIVER", "walletBalance": 100.0},
        "conversation_id": "test_conv_1",
    }
    
    result = await agent_graph.ainvoke(state)
    assert result["intent"] == "GREETING"
    assert "Hello Vikram" in result["final_response"]
    assert result["llm_call_count"] >= 1
    assert len(result["llm_calls"]) >= 1

@pytest.mark.asyncio
async def test_agent_policy_query_rag_flow():
    state: AgentState = {
        "messages": [{"role": "user", "content": "What is the cancellation policy?"}],
        "user": {"id": 1, "name": "Vikram", "email": "driver@smartpark.com", "role": "DRIVER"},
        "conversation_id": "test_conv_2",
    }
    
    result = await agent_graph.ainvoke(state)
    assert result["intent"] == "POLICY_QUERY"
    assert len(result["retrieved_docs"]) > 0
    assert result["rag_completed"] is True
    assert "cancellation" in result["final_response"].lower() or "refund" in result["final_response"].lower()

@pytest.mark.asyncio
async def test_agent_high_risk_confirmation_gate():
    # 1. First prompt asks to cancel -> should pause in PENDING_CONFIRMATION
    state: AgentState = {
        "messages": [{"role": "user", "content": "Cancel my booking #1024"}],
        "user": {"id": 1, "name": "Vikram", "email": "driver@smartpark.com", "role": "DRIVER"},
        "conversation_id": "test_conv_3",
    }
    
    result = await agent_graph.ainvoke(state)
    assert result["intent"] == "CANCEL_BOOKING"
    assert result["risk_level"] == "HIGH"
    assert result["requires_confirmation"] is True
    assert result["confirmation_state"] == "PENDING_CONFIRMATION"
    assert "Confirmation Required" in result["final_response"]

from unittest.mock import patch

@pytest.mark.asyncio
async def test_agent_confirmed_cancellation_execution():
    # 2. When confirmation action is sent -> transitions to execution and completes
    state: AgentState = {
        "messages": [{"role": "user", "content": "Cancel my booking #1024"}],
        "user": {"id": 1, "name": "Vikram", "email": "driver@smartpark.com", "role": "DRIVER"},
        "conversation_id": "test_conv_4",
        "confirmation_action": "CONFIRM",
    }
    
    mock_res = {
        "success": True,
        "statusCode": 200,
        "message": "Booking #1024 cancelled successfully. Refund of 100.0 credited.",
        "data": {"bookingId": 1024, "status": "CANCELLED", "refundAmount": 100.0},
    }
    with patch("app.tools.execute_tool", return_value=mock_res):
        result = await agent_graph.ainvoke(state)
        assert result["intent"] == "CANCEL_BOOKING"
        assert result["confirmation_state"] == "CONFIRMED"
        assert result["tool_completed"] is True
        assert result["tool_result"] is not None

@pytest.mark.asyncio
async def test_agent_rejected_cancellation_does_not_execute():
    # Create pending context first
    state_init: AgentState = {
        "messages": [{"role": "user", "content": "Cancel my booking #1024"}],
        "user": {"id": 99, "name": "Vikram", "email": "driver@smartpark.com", "role": "DRIVER"},
        "conversation_id": "test_conv_reject_1",
    }
    res1 = await agent_graph.ainvoke(state_init)
    assert res1["confirmation_state"] == "PENDING_CONFIRMATION"

    # Rejecting must NOT execute the cancellation tool
    state_reject: AgentState = {
        "messages": [
            {"role": "user", "content": "Cancel my booking #1024"},
            {"role": "assistant", "content": res1["final_response"]},
            {"role": "user", "content": "[CANCEL Action]"},
        ],
        "user": {"id": 99, "name": "Vikram", "email": "driver@smartpark.com", "role": "DRIVER"},
        "conversation_id": "test_conv_reject_1",
        "confirmation_action": "CANCEL",
    }
    with patch("app.tools.execute_tool") as mock_exec:
        res2 = await agent_graph.ainvoke(state_reject)
        mock_exec.assert_not_called()
        assert res2["confirmation_state"] == "FAILED"
        assert res2["requires_confirmation"] is False
        assert "No changes were made" in res2["final_response"]

@pytest.mark.asyncio
async def test_agent_cancel_without_id_does_not_invent_1024():
    with patch("app.config.settings.GROQ_API_KEY", ""):
        state: AgentState = {
            "messages": [{"role": "user", "content": "cancel booking"}],
            "user": {"id": 98, "name": "Vikram", "email": "driver@smartpark.com", "role": "DRIVER"},
            "conversation_id": "test_conv_no_id",
        }
        res = await agent_graph.ainvoke(state)
        assert res.get("requires_confirmation") is not True
        assert "1024" not in (res.get("final_response") or "")
