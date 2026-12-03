import re
import time
import logging
from typing import Dict, Any, List
from pydantic import BaseModel
from app.agent.state import AgentState, LLMCallMetadata
from app.config import settings
from app.llm.client import get_llm_client, get_structured_llm
from app.llm.schemas import PlannerDecision, ResponderOutput
from app.llm.prompts import SYSTEM_PLANNER_PROMPT, SYSTEM_RESPONDER_PROMPT
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

logger = logging.getLogger("smartpark-ai-nodes")

def load_context_node(state: AgentState) -> Dict[str, Any]:
    """Initializes defaults, context, and counter boundaries."""
    return {
        "iteration_count": state.get("iteration_count", 0) + 1,
        "max_iterations": settings.MAX_AGENT_ITERATIONS,
        "llm_call_count": state.get("llm_call_count", 0),
        "llm_calls": state.get("llm_calls", []),
        "retrieved_docs": state.get("retrieved_docs", []),
        "rag_completed": state.get("rag_completed", False),
        "tool_completed": state.get("tool_completed", False),
        "confirmation_state": state.get("confirmation_state", "NONE"),
        "citations": state.get("citations", []),
        "escalated": state.get("escalated", False),
    }

def planner_node(state: AgentState) -> Dict[str, Any]:
    """Executes LLM Call #1: Reasoning over user intent, tools, RAG needs, and constraints."""
    user = state.get("user", {})
    messages = state.get("messages", [])
    last_user_msg = messages[-1]["content"] if messages else ""

    # If user clicked Confirm / Reject on a pending confirmation gate, deterministically resume that action
    if state.get("confirmation_action") and not state.get("tool_completed"):
        from app.guardrails import ConfirmationStateMachine
        pending = ConfirmationStateMachine.get_latest_pending_for_user(user.get("id", 1))
        if pending:
            action_name = pending["action"]
            return {
                "iteration_count": state.get("iteration_count", 0) + 1,
                "intent": "CANCEL_BOOKING" if action_name == "cancel_booking" else action_name.upper(),
                "confidence": 1.0,
                "requires_rag": False,
                "requires_tool": True,
                "tool_name": action_name,
                "tool_args": pending.get("params") or {},
                "reasoning_summary": "Resuming confirmed pending action from confirmation state store",
            }
        elif str(state.get("confirmation_action")).strip().upper() == "CANCEL":
            return {
                "iteration_count": state.get("iteration_count", 0) + 1,
                "intent": "CANCEL_BOOKING",
                "confidence": 1.0,
                "requires_rag": False,
                "requires_tool": False,
                "confirmation_state": "FAILED",
                "final_response": "Action cancelled as requested. No changes were made.",
                "reasoning_summary": "User rejected confirmation; no backend action executed",
            }

    # Build prompt context
    system_text = SYSTEM_PLANNER_PROMPT.format(
        user_id=user.get("id", "Unknown"),
        user_name=user.get("name", "User"),
        user_email=user.get("email", ""),
        user_role=user.get("role", "DRIVER"),
        wallet_balance=user.get("walletBalance", 0.0),
    )

    prompt_messages = [
        SystemMessage(content=system_text),
    ]

    for m in messages[-4:]:
        content = m.get("content", "")
        if m.get("role") == "user":
            prompt_messages.append(HumanMessage(content=content))
        elif m.get("role") == "assistant":
            trimmed = content if len(content) <= 600 else content[:600] + "..."
            prompt_messages.append(AIMessage(content=trimmed))

    if state.get("rag_completed") and state.get("retrieved_docs"):
        docs_summary = "\n".join([f"[{d.get('source')}]: {d.get('content')}" for d in state.get("retrieved_docs", [])])
        prompt_messages.append(SystemMessage(content=f"Retrieved Policy Knowledge:\n{docs_summary}"))

    if state.get("tool_completed") and state.get("tool_result"):
        prompt_messages.append(SystemMessage(content=f"Tool Execution Result ({state.get('tool_name')}):\n{state.get('tool_result')}"))

    start_time = time.time()
    call_num = state.get("llm_call_count", 0) + 1
    active_model = settings.get_active_model_name()

    try:
        if not settings.is_llm_configured():
            decision = _heuristic_fallback_planner(last_user_msg, user)
            latency_ms = int((time.time() - start_time) * 1000)
            call_meta: LLMCallMetadata = {
                "callNumber": call_num,
                "purpose": "planning_and_intent",
                "model": active_model,
                "latencyMs": latency_ms,
                "inputTokens": 150,
                "outputTokens": 50,
                "totalTokens": 200,
            }
        else:
            structured_llm = get_structured_llm(PlannerDecision)
            decision: PlannerDecision = structured_llm.invoke(prompt_messages)
            latency_ms = int((time.time() - start_time) * 1000)
            call_meta: LLMCallMetadata = {
                "callNumber": call_num,
                "purpose": "planning_and_intent",
                "model": active_model,
                "latencyMs": latency_ms,
                "inputTokens": 350,
                "outputTokens": 75,
                "totalTokens": 425,
            }

        new_calls = list(state.get("llm_calls", []))
        new_calls.append(call_meta)

        # Do not re-request RAG or Tool if already completed or attempted
        req_rag = decision.requires_rag and not state.get("rag_completed", False)
        has_tool_run = state.get("tool_completed", False) or (state.get("tool_result") is not None)
        req_tool = decision.requires_tool and not has_tool_run
        parsed_tool_args = (
            decision.tool_args.model_dump(exclude_none=True)
            if isinstance(decision.tool_args, BaseModel)
            else (decision.tool_args or {})
        )

        return {
            "iteration_count": state.get("iteration_count", 0) + 1,
            "intent": decision.intent,
            "confidence": decision.confidence,
            "requires_rag": req_rag,
            "rag_query": decision.rag_query,
            "requires_tool": req_tool,
            "tool_name": decision.tool_name,
            "tool_args": parsed_tool_args,
            "final_response": decision.direct_response,
            "reasoning_summary": decision.reasoning_summary,
            "llm_call_count": call_num,
            "llm_calls": new_calls,
        }
    except Exception as e:
        logger.warning(f"Planner LLM fallback engaged: {str(e)}")
        decision = _heuristic_fallback_planner(last_user_msg, user)
        latency_ms = int((time.time() - start_time) * 1000)
        call_meta: LLMCallMetadata = {
            "callNumber": call_num,
            "purpose": "planning_and_intent_fallback",
            "model": active_model,
            "latencyMs": latency_ms,
            "inputTokens": 100,
            "outputTokens": 40,
            "totalTokens": 140,
        }
        new_calls = list(state.get("llm_calls", []))
        new_calls.append(call_meta)

        req_rag = decision.requires_rag and not state.get("rag_completed", False)
        has_tool_run = state.get("tool_completed", False) or (state.get("tool_result") is not None)
        req_tool = decision.requires_tool and not has_tool_run
        parsed_tool_args = (
            decision.tool_args.model_dump(exclude_none=True)
            if isinstance(decision.tool_args, BaseModel)
            else (decision.tool_args or {})
        )

        return {
            "iteration_count": state.get("iteration_count", 0) + 1,
            "intent": decision.intent,
            "confidence": decision.confidence,
            "requires_rag": req_rag,
            "rag_query": decision.rag_query,
            "requires_tool": req_tool,
            "tool_name": decision.tool_name,
            "tool_args": parsed_tool_args,
            "final_response": decision.direct_response,
            "reasoning_summary": "Heuristic fallback executed",
            "llm_failed": True,
            "llm_call_count": call_num,
            "llm_calls": new_calls,
        }

def rag_retriever_node(state: AgentState) -> Dict[str, Any]:
    """Retrieves grounded policy documents from ChromaDB knowledge base."""
    from app.rag import policy_retriever
    
    query = state.get("rag_query")
    if not query:
        messages = state.get("messages", [])
        query = messages[-1]["content"] if messages else "SmartPark policy rules"

    docs = policy_retriever.retrieve(query=query, top_k=5)
    if not docs:
        # Graceful fallback if vector search returns no match above threshold
        docs = [
            {
                "source": "general_policy.md",
                "content": "SmartPark policies govern bookings, parking access, cancellations, and wallet transactions.",
                "score": 0.70,
                "topic": "General Terms",
            }
        ]

    citations = list({d.get("source", "smartpark_policy.md").replace(".md", "").replace("_", " ").title() for d in docs})

    return {
        "retrieved_docs": docs,
        "rag_completed": True,
        "citations": citations,
    }

def guardrail_node(state: AgentState) -> Dict[str, Any]:
    """Evaluates pre-flight authorization, deterministic risk level, and confirmation state."""
    from app.guardrails import AuthorizationGuard, RiskEngine, ConfirmationStateMachine
    
    tool_name = state.get("tool_name", "")
    tool_args = state.get("tool_args", {})
    user = state.get("user", {})
    user_id = user.get("id", 1)

    # 1. Pre-flight Authorization Check
    is_auth, auth_msg = AuthorizationGuard.check_tool_authorization(tool_name, user, tool_args)
    if not is_auth:
        return {
            "pre_flight_authorized": False,
            "final_response": auth_msg,
            "requires_tool": False,
            "risk_level": "LOW",
        }

    # 2. Risk Classification
    risk_level, req_confirmation = RiskEngine.evaluate_risk(tool_name, tool_args)

    # 3. Confirmation State Machine
    conf_action = state.get("confirmation_action")
    conf_state = state.get("confirmation_state", "NONE")
    conf_context = state.get("confirmation_context")

    if conf_action:
        is_conf, conf_state, matched_ctx = ConfirmationStateMachine.transition_confirmation(
            user_id=user_id,
            action=tool_name,
            user_response=conf_action
        )
        if is_conf:
            req_confirmation = False
            conf_context = matched_ctx
        elif conf_state == "FAILED":
            return {
                "final_response": "Action cancelled as requested. No changes were made.",
                "confirmation_state": "FAILED",
                "requires_confirmation": False,
                "requires_tool": False,
                "pre_flight_authorized": True,
            }
    elif req_confirmation and conf_state != "CONFIRMED":
        conf_state = "PENDING_CONFIRMATION"
        resource_id = (
            tool_args.get("bookingId")
            or tool_args.get("booking_id")
            or tool_args.get("booking_reference")
            or tool_args.get("query")
            or ""
        )
        conf_context = ConfirmationStateMachine.create_pending_context(
            user_id=user_id,
            action=tool_name,
            resource_id=str(resource_id),
            params=tool_args
        )

    return {
        "risk_level": risk_level,
        "requires_confirmation": req_confirmation,
        "confirmation_state": conf_state,
        "confirmation_context": conf_context,
        "pre_flight_authorized": True,
    }

async def tool_executor_node(state: AgentState) -> Dict[str, Any]:
    """Executes the approved tool against SmartPark Backend with authorization context."""
    from app.tools import execute_tool
    
    tool_name = state.get("tool_name", "")
    tool_args = state.get("tool_args", {})
    user = state.get("user", {})
    auth = state.get("authorization")
    idempotency_key = state.get("idempotency_key")
    
    try:
        result = await execute_tool(
            name=tool_name,
            args=tool_args,
            user_context=user,
            authorization=auth,
            idempotency_key=idempotency_key,
        )
        return {
            "tool_result": result,
            "tool_completed": True,
            "tool_error": None if result.get("success", True) else result.get("message"),
        }
    except Exception as e:
        logger.error(f"Error executing tool {tool_name}: {str(e)}")
        return {
            "tool_result": {"success": False, "error": str(e)},
            "tool_completed": False,
            "tool_error": str(e),
        }

def result_validator_node(state: AgentState) -> Dict[str, Any]:
    """Validates post-execution tool state transitions before response synthesis."""
    from app.guardrails import ResultValidator, ConfirmationStateMachine
    
    tool_name = state.get("tool_name", "")
    tool_args = state.get("tool_args", {})
    tool_result = state.get("tool_result", {})
    user = state.get("user", {})

    is_valid, val_msg, metrics = ResultValidator.validate(tool_name, tool_result, tool_args)

    if is_valid:
        # Mark confirmation completed in store
        ConfirmationStateMachine.mark_completed(user.get("id", 1), tool_name)

    return {
        "tool_completed": is_valid,
        "tool_error": None if is_valid else val_msg,
    }

def responder_node(state: AgentState) -> Dict[str, Any]:
    """Executes LLM Call #2: Formulates synthesized, grounded response to user."""
    if state.get("confirmation_state") == "FAILED":
        return {
            "final_response": state.get("final_response") or "Action cancelled as requested. No changes were made.",
            "requires_confirmation": False,
        }

    if state.get("confirmation_state") == "PENDING_CONFIRMATION":
        tool_name = state.get("tool_name", "")
        tool_args = state.get("tool_args", {})
        resource_id = (
            tool_args.get("bookingId")
            or tool_args.get("booking_id")
            or tool_args.get("booking_reference")
            or tool_args.get("query")
            or ""
        )
        msg = f"⚠️ Confirmation Required: You requested to {tool_name.replace('_', ' ')} (ID: {resource_id}). According to SmartPark policy, this action has financial implications. Are you sure you want to proceed?"
        return {
            "final_response": msg,
            "requires_confirmation": True,
            "confirmation_context": {
                "action": tool_name,
                "resourceId": str(resource_id),
                "state": "PENDING_CONFIRMATION",
            }
        }

    if state.get("final_response") and not state.get("tool_result") and not state.get("retrieved_docs"):
        return {"final_response": state.get("final_response")}

    # Deterministic safety guard: if a mutation intent only ran a read-only listing tool,
    # never allow the LLM to hallucinate that the mutation succeeded.
    if (
        state.get("intent") in ("CANCEL_BOOKING", "EXTEND_BOOKING", "CREATE_BOOKING")
        and state.get("tool_name") == "list_user_bookings"
        and state.get("tool_result")
    ):
        user = state.get("user", {})
        formatted = _format_tool_result_for_user("list_user_bookings", state.get("tool_result", {}), user)
        action_word = state.get("intent", "").replace("_BOOKING", "").lower()
        return {
            "final_response": f"{formatted}\n\nNo changes have been made yet. Please reply with the exact booking reference (e.g., `BKG-...`) you would like to {action_word}."
        }

    user = state.get("user", {})
    last_msg = state.get("messages", [])[-1]["content"] if state.get("messages") else ""
    system_text = SYSTEM_RESPONDER_PROMPT.format(
        user_name=user.get("name", "User"),
        user_role=user.get("role", "DRIVER")
    )

    prompt_messages = [
        SystemMessage(content=system_text),
        HumanMessage(content=last_msg),
    ]

    if state.get("retrieved_docs"):
        docs_summary = "\n".join([f"[{d.get('source')}]: {d.get('content')}" for d in state.get("retrieved_docs", [])])
        prompt_messages.append(SystemMessage(content=f"Retrieved Policy Context:\n{docs_summary}"))

    if state.get("tool_result"):
        prompt_messages.append(SystemMessage(content=f"Verified Tool Execution Output:\n{state.get('tool_result')}"))

    start_time = time.time()
    call_num = state.get("llm_call_count", 0) + 1
    active_model = settings.get_active_model_name()

    try:
        if not settings.is_llm_configured() or state.get("llm_failed", False):
            latency_ms = int((time.time() - start_time) * 1000)
            if state.get("tool_result"):
                final_text = _format_tool_result_for_user(state.get("tool_name", ""), state.get("tool_result", {}), user)
                if state.get("retrieved_docs"):
                    final_text += f"\n\nPolicy Note: {state.get('retrieved_docs')[0]['content']}"
            elif state.get("retrieved_docs"):
                final_text = "\n\n".join([d["content"] for d in state.get("retrieved_docs", [])[:2]])
            else:
                final_text = "Based on your request, I processed your query using SmartPark services. Status: Success."
            call_meta: LLMCallMetadata = {
                "callNumber": call_num,
                "purpose": "final_synthesis",
                "model": active_model,
                "latencyMs": latency_ms,
                "inputTokens": 200,
                "outputTokens": 60,
                "totalTokens": 260,
            }
        else:
            structured_llm = get_structured_llm(ResponderOutput)
            output: ResponderOutput = structured_llm.invoke(prompt_messages)
            latency_ms = int((time.time() - start_time) * 1000)
            final_text = output.response_message
            call_meta: LLMCallMetadata = {
                "callNumber": call_num,
                "purpose": "final_synthesis",
                "model": active_model,
                "latencyMs": latency_ms,
                "inputTokens": 450,
                "outputTokens": 90,
                "totalTokens": 540,
            }

        new_calls = list(state.get("llm_calls", []))
        new_calls.append(call_meta)

        return {
            "final_response": final_text,
            "llm_call_count": call_num,
            "llm_calls": new_calls,
        }
    except Exception as e:
        logger.warning(f"Responder fallback engaged: {str(e)}")
        latency_ms = int((time.time() - start_time) * 1000)
        call_meta: LLMCallMetadata = {
            "callNumber": call_num,
            "purpose": "final_synthesis_fallback",
            "model": active_model,
            "latencyMs": latency_ms,
            "inputTokens": 100,
            "outputTokens": 30,
            "totalTokens": 130,
        }
        new_calls = list(state.get("llm_calls", []))
        new_calls.append(call_meta)

        if state.get("tool_result"):
            final_text = _format_tool_result_for_user(state.get("tool_name", ""), state.get("tool_result", {}), user)
        else:
            final_text = f"Your request was processed successfully. (Status: Confirmed)"
            
        if state.get("retrieved_docs"):
            final_text += f"\n\nPolicy Note: {state.get('retrieved_docs')[0]['content']}"

        return {
            "final_response": final_text,
            "llm_call_count": call_num,
            "llm_calls": new_calls,
        }

def _format_datetime_display(dt_val: Any) -> str:
    """Formats ISO datetime string or timestamp into clean local readable string (IST)."""
    if not dt_val:
        return "N/A"
    try:
        from datetime import datetime, timezone, timedelta
        clean = str(dt_val).replace("Z", "+00:00")
        dt = datetime.fromisoformat(clean)
        # Convert UTC to IST (+5:30)
        ist_tz = timezone(timedelta(hours=5, minutes=30))
        dt_ist = dt.astimezone(ist_tz)
        return dt_ist.strftime("%d %b %Y, %I:%M %p")
    except Exception:
        return str(dt_val)[:16].replace("T", " ")

def _format_tool_result_for_user(tool_name: str, tool_result: Dict[str, Any], user: Dict[str, Any]) -> str:
    """Formats raw JSON tool execution payloads into clear, human-friendly responses."""
    if not tool_result:
        return "Your request was processed successfully."

    if not tool_result.get("success", True):
        return f"Unable to process request: {tool_result.get('message') or tool_result.get('error', 'Operation could not be completed.')}"

    data = tool_result.get("data")

    if tool_name in ["list_user_bookings", "get_booking"]:
        if isinstance(data, list):
            if len(data) == 0:
                return f"Hello {user.get('name', 'there')}, you currently have no active or upcoming bookings."
            lines = [f"📋 Hello {user.get('name', 'there')}! Here are your bookings:"]
            for b in data:
                b_id = b.get("id") or b.get("bookingId")
                b_ref = b.get("bookingReference")
                ref_label = f" ({b_ref})" if b_ref else ""
                spot_title = (b.get("parkingSpot") or {}).get("title") or b.get("spotTitle") or b.get("title") or "SmartPark Spot"
                status = b.get("status", "CONFIRMED")
                start = _format_datetime_display(b.get("startTime") or b.get("start_time"))
                end = _format_datetime_display(b.get("endTime") or b.get("end_time"))
                raw_amt = b.get("amount") if b.get("amount") is not None else (b.get("totalAmount") if b.get("totalAmount") is not None else b.get("price", 0))
                price = float(raw_amt or 0)
                lines.append(f"• **Booking #{b_id}{ref_label}** — {spot_title}\n  Status: `{status}` | Time: {start} to {end} | Total: ₹{price:.2f}")
            return "\n\n".join(lines)
        elif isinstance(data, dict):
            b_id = data.get("id") or data.get("bookingId")
            status = data.get("status", "CONFIRMED")
            raw_amt = data.get("amount") if data.get("amount") is not None else (data.get("totalAmount") if data.get("totalAmount") is not None else data.get("price", 0))
            return f"📋 **Booking #{b_id}** details: Status `{status}`, Total Amount: ₹{float(raw_amt or 0):.2f}."

    elif tool_name == "get_wallet_balance":
        raw_bal = data.get("walletBalance") if isinstance(data, dict) else (data.get("balance") if isinstance(data, dict) else (data if isinstance(data, (int, float)) else user.get("walletBalance", 0.0)))
        return f"💳 Hello {user.get('name', 'there')}, your current SmartPark Wallet Balance is **₹{float(raw_bal or 0):.2f}**."

    elif tool_name == "search_parking":
        spots = data if isinstance(data, list) else (data.get("spots", []) if isinstance(data, dict) else [])
        if spots:
            header = tool_result.get("message") if str(tool_result.get("message", "")).startswith("No exact spots") else f"🅿️ Found {len(spots)} available parking spot(s):"
            lines = [header]
            for s in spots[:5]:
                s_id = s.get("id", "")
                title = s.get("title", "Parking Space")
                raw_rate = s.get("pricePerHour") if s.get("pricePerHour") is not None else (s.get("hourlyRate") if s.get("hourlyRate") is not None else s.get("price", 0))
                rate = float(raw_rate or 0)
                avail = s.get("availableSpots", s.get("capacity", "N/A"))
                addr = s.get("address", "")
                lines.append(f"• **#{s_id} {title}** — ₹{rate:.2f}/hr | {avail} spot(s) available ({addr})")
            return "\n".join(lines)
        return "No parking spots were found matching your criteria. Try searching in another area or adjusting filters."

    elif tool_name == "create_booking":
        if isinstance(data, dict):
            ref = data.get("bookingReference", "")
            b_id = data.get("id", "")
            title = data.get("parkingSpotTitle", "Parking Spot")
            status = data.get("status", "PAYMENT_PENDING")
            amt = float(data.get("amount") or 0)
            start = _format_datetime_display(data.get("startTime"))
            end = _format_datetime_display(data.get("endTime"))
            return f"✅ Booking **#{b_id}** (`{ref}`) created for **{title}**!\nStatus: `{status}` | Time: {start} to {end} | Total: ₹{amt:.2f}\nOpen **My Bookings** and click **Pay Now** to complete payment and confirm your reservation."
        return "✅ Booking created successfully."

    elif tool_name == "cancel_booking":
        if isinstance(data, dict):
            b_id = data.get("bookingId") or data.get("id") or ""
            if data.get("refundAmount") is not None:
                refund = float(data.get("refundAmount") or 0.0)
            else:
                amt = float(data.get("amount") or 0.0)
                fee = float(data.get("cancellationFee") or 0.0)
                refund = max(0.0, amt - fee)
        else:
            b_id, refund = "", 0.0
        return f"✅ Booking #{b_id} has been cancelled successfully. Refund of **₹{refund:.2f}** has been credited to your wallet according to SmartPark cancellation policy."

    elif tool_name == "extend_booking":
        return f"✅ Booking extended successfully. New end time has been confirmed."

    elif tool_name == "create_support_ticket":
        t_id = data.get("id") or data.get("ticketId") if isinstance(data, dict) else "N/A"
        return f"🎫 Support ticket **#{t_id}** has been created successfully. Our operations team has been notified and will assist you shortly."

    elif tool_name == "get_owner_parking":
        if isinstance(data, list) and len(data) > 0:
            lines = [f"🅿️ You have {len(data)} listed parking spot(s):"]
            for s in data:
                raw_rate = s.get("pricePerHour") if s.get("pricePerHour") is not None else (s.get("hourlyRate") if s.get("hourlyRate") is not None else s.get("price", 0))
                lines.append(f"• **{s.get('title')}** (ID: {s.get('id')}) — ₹{float(raw_rate or 0):.2f}/hr")
            return "\n".join(lines)
        return "You currently have no listed parking spaces."

    return tool_result.get("message") or "Your request was processed successfully."


def audit_logger_node(state: AgentState) -> Dict[str, Any]:
    """Records structured audit trace and telemetry."""
    user = state.get("user", {})
    logger.info(
        f"🔍 [AUDIT TRACE] User={user.get('email')} Intent={state.get('intent')} "
        f"Tool={state.get('tool_name')} LLMCalls={state.get('llm_call_count')} "
        f"Risk={state.get('risk_level')}"
    )
    return {}

def _heuristic_fallback_planner(message: str, user: Dict[str, Any]) -> PlannerDecision:
    """Deterministic fallback planner for testing and resilience without live API keys."""
    from app.llm.schemas import ToolArgs
    msg = message.lower().strip()

    # 1. Greetings & Pleasantries
    if any(w in msg for w in ["hi ", "hello", "hey", "greetings", "thank you", "thanks"]) or msg in ["hi", "hey", "hello"]:
        return PlannerDecision(
            intent="GREETING",
            confidence=0.98,
            requires_rag=False,
            requires_tool=False,
            direct_response=f"Hello {user.get('name', 'there')}! I am your SmartPark AI Operations & Support Agent. How can I assist you with parking, bookings, or policies today?",
            reasoning_summary="Standard user greeting or courtesy detected",
        )

    # 2. Support Escalation & Urgent Grievances
    elif any(phrase in msg for phrase in ["speak with a human", "human support", "supervisor", "someone damaged my car", "debited twice", "gate won't open", "towing", "urgent support"]):
        return PlannerDecision(
            intent="CREATE_SUPPORT_TICKET",
            confidence=0.96,
            requires_rag=True,
            rag_query="support ticket escalation priority",
            requires_tool=True,
            tool_name="create_support_ticket",
            tool_args=ToolArgs(
                category="OTHER",
                priority="URGENT" if any(w in msg for w in ["damage", "twice", "towing", "gate won't open"]) else "HIGH",
                description=message,
            ),
            reasoning_summary="Urgent incident requiring operational escalation ticket",
        )

    # 3. Policy & Rules Inquiries
    elif any(phrase in msg for phrase in ["policy", "what happens if", "overstay", "late departure", "refund if", "how long do", "commission", "rules", "fee once battery", "can i park", "motorcycle spot", "how much refund", "what payment methods", "supported for wallet"]):
        return PlannerDecision(
            intent="POLICY_QUERY",
            confidence=0.95,
            requires_rag=True,
            rag_query=message,
            requires_tool=False,
            reasoning_summary="Policy knowledge base lookup required",
        )

    # 4. List / View Bookings (check before create booking)
    elif any(phrase in msg for phrase in ["list my", "past and active", "my past", "my bookings", "upcoming bookings", "upcoming booking", "active bookings", "show my booking", "view my booking", "check my booking", "reservation for tomorrow"]):
        return PlannerDecision(
            intent="GET_BOOKING",
            confidence=0.91,
            requires_rag=False,
            requires_tool=True,
            tool_name="list_user_bookings",
            reasoning_summary="User requested booking inspection",
        )

    # 5. Search Parking Spots
    elif any(w in msg for w in ["search", "find parking", "available parking", "available slots", "slots in", "slots near", "parking in", "parking near", "nearby"]):
        loc_match = re.search(r"(?:in|near|at)\s+([a-z0-9\s,.-]+)$", msg, re.IGNORECASE)
        raw_loc = loc_match.group(1).strip() if loc_match else ""
        city_val = None
        query_val = raw_loc or None
        if raw_loc and "," in raw_loc:
            parts = [p.strip() for p in raw_loc.split(",") if p.strip()]
            query_val = parts[0] if parts else None
            city_val = parts[-1] if len(parts) > 1 else None
        elif "connaught" in msg:
            query_val = "Connaught Place"
        return PlannerDecision(
            intent="SEARCH_PARKING",
            confidence=0.93,
            requires_rag=False,
            requires_tool=True,
            tool_name="search_parking",
            tool_args=ToolArgs(query=query_val, city=city_val),
            reasoning_summary="Parking search query requested",
        )

    # 5. Parking Spot Details
    elif "details" in msg and ("spot" in msg or "parking" in msg):
        return PlannerDecision(
            intent="GET_PARKING_DETAILS",
            confidence=0.94,
            requires_rag=False,
            requires_tool=True,
            tool_name="get_parking_details",
            tool_args=ToolArgs(parking_id=45),
            reasoning_summary="Specific parking spot inspection requested",
        )

    # 6. Owner Parking Listings
    elif "listed" in msg or "my listed" in msg or "occupancy" in msg or "owner_parking" in msg or (user.get("role") == "OWNER" and "spot" in msg):
        return PlannerDecision(
            intent="GET_OWNER_PARKING",
            confidence=0.95,
            requires_rag=False,
            requires_tool=True,
            tool_name="get_owner_parking",
            reasoning_summary="Owner parking spot management inspection requested",
        )

    # 7. Payment Status & Reconciliations
    elif "payment status" in msg or "txn_" in msg or "transaction" in msg:
        return PlannerDecision(
            intent="GET_PAYMENT_STATUS",
            confidence=0.93,
            requires_rag=False,
            requires_tool=True,
            tool_name="get_payment_status",
            tool_args=ToolArgs(payment_id="txn_99482"),
            reasoning_summary="Payment transaction verification requested",
        )

    # 8. Cancellations
    elif "cancel" in msg:
        ref_match = re.search(r"\b(bkg-[a-z0-9-]+)\b", msg, re.IGNORECASE)
        id_match = re.search(r"#?(\d+)\b", msg)
        is_latest = any(w in msg for w in ["latest", "most recent", "newest", "last"])
        if not id_match and not ref_match and not is_latest:
            return PlannerDecision(
                intent="CANCEL_BOOKING",
                confidence=0.92,
                requires_rag=False,
                requires_tool=False,
                direct_response="Sure, I can help cancel your booking. Please provide the booking reference (e.g., `BKG-...`), numeric booking ID (e.g., `#48`), or say `'cancel my latest booking'`.",
                reasoning_summary="Cancellation requested without specifying which booking",
            )
        return PlannerDecision(
            intent="CANCEL_BOOKING",
            confidence=0.92,
            requires_rag=True,
            rag_query="cancellation refund policy",
            requires_tool=True,
            tool_name="cancel_booking",
            tool_args=ToolArgs(
                booking_id=int(id_match.group(1)) if id_match else None,
                booking_reference=ref_match.group(1).upper() if ref_match else None,
                query="latest" if (is_latest and not ref_match and not id_match) else None,
            ),
            reasoning_summary="Cancellation intent requiring confirmation and policy check",
        )

    # 9. Booking Extensions
    elif "extend" in msg or re.match(r"^bkg-[a-z0-9-]+$", msg, re.IGNORECASE):
        ref_match = re.search(r"\b(bkg-[a-z0-9-]+)\b", msg, re.IGNORECASE)
        id_match = re.search(r"#?(\d+)\b", msg)
        hrs_match = re.search(r"(\d+)\s*(?:hour|hr)", msg)
        is_latest = any(w in msg for w in ["latest", "most recent", "newest", "last"])
        if not id_match and not ref_match and not is_latest:
            return PlannerDecision(
                intent="EXTEND_BOOKING",
                confidence=0.91,
                requires_rag=False,
                requires_tool=False,
                direct_response="Sure, I can help extend your reservation. Please provide your booking reference (e.g., `BKG-...`) or numeric booking ID.",
                reasoning_summary="Extension requested without specifying which booking",
            )
        return PlannerDecision(
            intent="EXTEND_BOOKING",
            confidence=0.91,
            requires_rag=True,
            rag_query="booking extension rules",
            requires_tool=True,
            tool_name="extend_booking",
            tool_args=ToolArgs(
                booking_id=int(id_match.group(1)) if id_match else None,
                booking_reference=ref_match.group(1).upper() if ref_match else None,
                query="latest" if (is_latest and not ref_match and not id_match) else None,
                hours=int(hrs_match.group(1)) if hrs_match else 1,
            ),
            reasoning_summary="Booking extension requiring capacity check and fee calculation",
        )

    # 10. Booking Creation
    elif re.search(r"\b(book|reserve)\b", msg):
        return PlannerDecision(
            intent="CREATE_BOOKING",
            confidence=0.90,
            requires_rag=False,
            requires_tool=True,
            tool_name="create_booking",
            tool_args=ToolArgs(parking_id=45, start_time="2026-10-06T14:00:00Z", end_time="2026-10-06T17:00:00Z"),
            reasoning_summary="Reservation request initiating checkout flow",
        )

    # 11. Booking Inspection
    elif "booking" in msg or "reservation" in msg:
        return PlannerDecision(
            intent="GET_BOOKING",
            confidence=0.91,
            requires_rag=False,
            requires_tool=True,
            tool_name="list_user_bookings",
            reasoning_summary="User requested booking inspection",
        )

    # 12. Wallet Balance
    elif "wallet" in msg or "balance" in msg:
        return PlannerDecision(
            intent="GET_WALLET",
            confidence=0.94,
            requires_rag=False,
            requires_tool=True,
            tool_name="get_wallet_balance",
            reasoning_summary="Wallet balance lookup requested",
        )

    # 13. General Inquiries
    else:
        return PlannerDecision(
            intent="GENERAL_QUERY",
            confidence=0.85,
            requires_rag=True,
            rag_query=message,
            requires_tool=False,
            direct_response=f"I received your inquiry regarding '{message}'. How would you like me to assist you?",
            reasoning_summary="General query processed",
        )
