from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List, Literal

ToolNameLiteral = Literal[
    "search_parking",
    "get_parking_details",
    "get_owner_parking",
    "get_booking",
    "list_user_bookings",
    "create_booking",
    "cancel_booking",
    "extend_booking",
    "get_payment_status",
    "get_refund_status",
    "get_wallet_balance",
    "create_support_ticket",
    "get_support_ticket",
]

class ToolArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: Optional[str] = Field(
        None,
        description="Search locality, landmark, or area name ONLY (e.g. 'Connaught Place', 'Sector 62') without filler words"
    )
    city: Optional[str] = Field(
        None,
        description="City filter e.g. 'New Delhi', 'Noida', 'Greater Noida', 'Mumbai'"
    )
    max_price: Optional[float] = Field(None, description="Maximum hourly rate in INR")
    parking_id: Optional[int] = Field(None, description="Parking spot numeric ID")
    parking_spot_id: Optional[int] = Field(None, description="Parking spot ID for create_booking")
    booking_id: Optional[int] = Field(None, description="Booking numeric ID")
    booking_reference: Optional[str] = Field(
        None,
        description="Booking reference code e.g. 'BKG-9801-8120'"
    )
    hours: Optional[int] = Field(None, description="Extension duration in hours (1-24)")
    start_time: Optional[str] = Field(None, description="ISO-8601 start timestamp")
    end_time: Optional[str] = Field(None, description="ISO-8601 end timestamp")
    vehicle_number: Optional[str] = Field(None, description="Vehicle registration plate")
    vehicle_type: Optional[str] = Field(None, description="Vehicle type: CAR, SUV, BIKE, EV")
    payment_id: Optional[str] = Field(None, description="Payment transaction ID")
    ticket_id: Optional[int] = Field(None, description="Support ticket numeric ID")
    category: Optional[str] = Field(None, description="Ticket category: BOOKING, PAYMENT, REFUND, PARKING, TECHNICAL, OTHER")
    priority: Optional[str] = Field(None, description="Ticket priority: LOW, MEDIUM, HIGH, URGENT")
    description: Optional[str] = Field(None, description="Detailed description for support ticket")
    ai_summary: Optional[str] = Field(None, description="AI summary for support ticket")

class PlannerDecision(BaseModel):
    model_config = ConfigDict(extra="forbid")

    intent: str = Field(
        ...,
        description="Categorized user intent e.g. GREETING, SEARCH_PARKING, GET_PARKING_DETAILS, GET_OWNER_PARKING, GET_BOOKING, CREATE_BOOKING, CANCEL_BOOKING, EXTEND_BOOKING, GET_WALLET, GET_PAYMENT_STATUS, GET_REFUND_STATUS, POLICY_QUERY, CREATE_SUPPORT_TICKET, GET_SUPPORT_TICKET, GENERAL_QUERY, UNKNOWN"
    )
    confidence: float = Field(
        default=0.9,
        description="Confidence score between 0.0 and 1.0 for the categorized intent"
    )
    requires_rag: bool = Field(
        default=False,
        description="True if the request asks about rules, overstay/penalties, refund policies, booking constraints, EV rules, or terms"
    )
    rag_query: Optional[str] = Field(
        None,
        description="Optimized semantic search query for the policy knowledge base"
    )
    requires_tool: bool = Field(
        default=False,
        description="True if live SmartPark data inspection or action execution is needed"
    )
    tool_name: Optional[ToolNameLiteral] = Field(
        None,
        description="Exact name of tool to invoke when requires_tool is True"
    )
    tool_args: Optional[ToolArgs] = Field(
        default=None,
        description="Typed arguments object matching the selected tool"
    )
    direct_response: Optional[str] = Field(
        None,
        description="Direct answer if no tool or RAG retrieval is required (e.g. simple greeting or security refusal)"
    )
    reasoning_summary: Optional[str] = Field(
        None,
        description="Brief 1-sentence internal summary of the planning rationale"
    )

class ResponderOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    response_message: str = Field(
        ...,
        description="Final user-facing natural language response synthesized from verified facts"
    )
    citations: List[str] = Field(
        default_factory=list,
        description="Document titles or policy sources cited in the response"
    )
    escalate_to_human: bool = Field(
        default=False,
        description="True if the user's issue cannot be resolved safely and requires a human ticket"
    )
    escalation_reason: Optional[str] = Field(
        None,
        description="Reason for human escalation if applicable"
    )
