import time
import uuid
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from app.agent.graph import agent_graph
from app.agent.state import AgentState
from app.memory.conversation import conversation_memory
from app.observability import record_chat_metrics, StructuredAuditLogger

router = APIRouter()

class UserContext(BaseModel):
    id: int
    email: str
    name: str
    role: str
    walletBalance: float = 0.0

class ChatRequest(BaseModel):
    message: str = Field(..., description="User natural language request")
    conversationId: Optional[str] = Field(None, description="Client conversation / session ID")
    confirmationAction: Optional[str] = Field(None, description="Explicit confirmation response e.g. CONFIRM or CANCEL")
    user: UserContext

class LLMCallRecord(BaseModel):
    callNumber: int
    purpose: str
    model: str
    latencyMs: int
    totalTokens: int

class ChatResponse(BaseModel):
    success: bool
    conversationId: str
    message: str
    intent: Optional[str] = None
    confidence: Optional[float] = None
    requiresConfirmation: bool = False
    confirmationContext: Optional[Dict[str, Any]] = None
    actionResult: Optional[Dict[str, Any]] = None
    citations: Optional[List[str]] = None
    escalated: bool = False
    ticketId: Optional[int] = None
    llmCallCount: int = 1
    llmCalls: Optional[List[Dict[str, Any]]] = None

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest, authorization: Optional[str] = Header(None)):
    conv_id = request.conversationId or f"conv_{uuid.uuid4().hex[:12]}"
    start_time = time.time()

    # 1. Retrieve Historical Session Memory
    session = conversation_memory.get_session(conv_id)
    history_messages = list(session.get("messages", []))
    history_messages.append({"role": "user", "content": request.message})

    # 2. Build Initial Agent State
    initial_state: AgentState = {
        "messages": history_messages,
        "user": request.user.model_dump(),
        "authorization": authorization,
        "conversation_id": conv_id,
        "confirmation_action": request.confirmationAction,
        "iteration_count": 0,
        "llm_call_count": 0,
        "llm_calls": [],
        "retrieved_docs": [],
        "citations": [],
    }

    try:
        # 3. Execute LangGraph Agent State Machine
        final_state = await agent_graph.ainvoke(initial_state)

        total_latency = time.time() - start_time
        total_latency_ms = int(total_latency * 1000)

        # 4. Save Updated Session History
        final_msg = final_state.get("final_response") or "I have processed your request."
        history_messages.append({"role": "assistant", "content": final_msg})
        conversation_memory.save_session(conv_id, history_messages, {"intent": final_state.get("intent")})

        # 5. Record Metrics & Audit Log
        record_chat_metrics(final_state, total_latency, status="success")
        StructuredAuditLogger.log_agent_interaction(final_state, total_latency_ms, conv_id)

        # 6. Return Response
        return ChatResponse(
            success=True,
            conversationId=conv_id,
            message=final_msg,
            intent=final_state.get("intent"),
            confidence=final_state.get("confidence"),
            requiresConfirmation=final_state.get("requires_confirmation", False),
            confirmationContext=final_state.get("confirmation_context"),
            actionResult=final_state.get("tool_result"),
            citations=final_state.get("citations"),
            escalated=final_state.get("escalated", False),
            ticketId=final_state.get("ticket_id"),
            llmCallCount=final_state.get("llm_call_count", 1),
            llmCalls=final_state.get("llm_calls"),
        )
    except Exception as e:
        total_latency = time.time() - start_time
        total_latency_ms = int(total_latency * 1000)
        err_state = {
            "intent": "ERROR",
            "user": request.user.model_dump(),
            "llm_calls": [],
            "pre_flight_authorized": False,
            "escalated": True,
        }
        record_chat_metrics(err_state, total_latency, status="error")
        StructuredAuditLogger.log_agent_interaction(err_state, total_latency_ms, conv_id)

        return ChatResponse(
            success=False,
            conversationId=conv_id,
            message=f"I encountered a temporary issue processing your request: {str(e)}",
            intent="ERROR",
            requiresConfirmation=False,
            escalated=True,
        )
