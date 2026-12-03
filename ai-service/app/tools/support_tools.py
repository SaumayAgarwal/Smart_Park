from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from app.tools.base import BaseSmartParkTool
from app.tools.client import api_client

class CreateSupportTicketInput(BaseModel):
    booking_id: Optional[int] = Field(None, description="Optional associated booking ID")
    category: Optional[str] = Field("OTHER", description="Category: BOOKING, PAYMENT, REFUND, PARKING, TECHNICAL, OTHER")
    priority: Optional[str] = Field("MEDIUM", description="Priority: LOW, MEDIUM, HIGH, URGENT")
    description: str = Field(..., description="Detailed description of the customer issue or escalation reason")
    ai_summary: Optional[str] = Field(None, description="AI-generated summary of the conversation or failure")

class CreateSupportTicketTool(BaseSmartParkTool):
    name = "create_support_ticket"
    description = "Create a formal customer support ticket for human staff review when an issue cannot be resolved by AI or requires manual escalation."
    risk_level = "MEDIUM"
    is_mutation = True
    idempotent = True
    allowed_roles = ["DRIVER", "OWNER", "ADMIN"]

    async def execute(
        self,
        args: Dict[str, Any],
        user_context: Dict[str, Any],
        authorization: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        body = {
            "bookingId": args.get("booking_id") or args.get("bookingId"),
            "category": args.get("category", "OTHER"),
            "priority": args.get("priority", "MEDIUM"),
            "description": args.get("description", "User requested human support escalation."),
            "aiSummary": args.get("ai_summary") or args.get("aiSummary") or "Automated AI Escalation",
            "aiConfidence": 0.85,
        }

        return await api_client.request(
            method="POST",
            path="/api/support/tickets",
            json_data=body,
            authorization=authorization,
            user_context=user_context,
            idempotency_key=idempotency_key,
        )

class GetSupportTicketInput(BaseModel):
    ticket_id: int = Field(..., description="Unique ID of the support ticket")

class GetSupportTicketTool(BaseSmartParkTool):
    name = "get_support_ticket"
    description = "Check the status, assigned priority, and resolution details of an existing support ticket."
    risk_level = "LOW"
    is_mutation = False
    allowed_roles = ["DRIVER", "OWNER", "ADMIN"]

    async def execute(
        self,
        args: Dict[str, Any],
        user_context: Dict[str, Any],
        authorization: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        ticket_id = args.get("ticket_id") or args.get("ticketId")
        if not ticket_id:
            return {"success": False, "message": "ticket_id is required"}

        return await api_client.request(
            method="GET",
            path=f"/api/support/tickets/{ticket_id}",
            authorization=authorization,
            user_context=user_context,
        )
