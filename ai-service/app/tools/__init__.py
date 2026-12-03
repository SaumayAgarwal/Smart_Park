from typing import Dict, Any, Optional
from app.tools.base import BaseSmartParkTool
from app.tools.parking_tools import SearchParkingTool, GetParkingDetailsTool, GetOwnerParkingTool
from app.tools.booking_tools import (
    GetBookingTool,
    ListUserBookingsTool,
    CreateBookingTool,
    CancelBookingTool,
    ExtendBookingTool,
)
from app.tools.payment_tools import GetWalletBalanceTool, GetPaymentStatusTool, GetRefundStatusTool
from app.tools.support_tools import CreateSupportTicketTool, GetSupportTicketTool

# Register all operational tools
_TOOL_REGISTRY: Dict[str, BaseSmartParkTool] = {
    "search_parking": SearchParkingTool(),
    "get_parking_details": GetParkingDetailsTool(),
    "get_owner_parking": GetOwnerParkingTool(),
    "get_booking": GetBookingTool(),
    "list_user_bookings": ListUserBookingsTool(),
    "create_booking": CreateBookingTool(),
    "cancel_booking": CancelBookingTool(),
    "extend_booking": ExtendBookingTool(),
    "get_wallet_balance": GetWalletBalanceTool(),
    "get_payment_status": GetPaymentStatusTool(),
    "get_refund_status": GetRefundStatusTool(),
    "create_support_ticket": CreateSupportTicketTool(),
    "get_support_ticket": GetSupportTicketTool(),
}

def get_tool(name: str) -> Optional[BaseSmartParkTool]:
    """Returns the tool instance for a given tool name."""
    return _TOOL_REGISTRY.get(name)

def get_all_tools() -> Dict[str, BaseSmartParkTool]:
    """Returns dictionary of all registered SmartPark tools."""
    return _TOOL_REGISTRY

async def execute_tool(
    name: str,
    args: Dict[str, Any],
    user_context: Dict[str, Any],
    authorization: Optional[str] = None,
    idempotency_key: Optional[str] = None,
) -> Dict[str, Any]:
    """Executes a tool by name with authorization context and parameters."""
    tool = get_tool(name)
    if not tool:
        return {
            "success": False,
            "statusCode": 404,
            "message": f"Tool '{name}' is not recognized in the SmartPark tool catalog.",
            "error": "UNKNOWN_TOOL",
        }

    return await tool.execute(
        args=args,
        user_context=user_context,
        authorization=authorization,
        idempotency_key=idempotency_key,
    )
