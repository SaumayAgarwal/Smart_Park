from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from app.tools.base import BaseSmartParkTool
from app.tools.booking_tools import resolve_booking_id
from app.tools.client import api_client

class GetWalletBalanceTool(BaseSmartParkTool):
    name = "get_wallet_balance"
    description = "Check the current available SmartPark wallet balance in INR for the authenticated user."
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
        return await api_client.request(
            method="GET",
            path="/api/wallet/balance",
            authorization=authorization,
            user_context=user_context,
        )

class GetPaymentStatusInput(BaseModel):
    booking_id: int = Field(..., description="Booking ID to check payment status for")

class GetPaymentStatusTool(BaseSmartParkTool):
    name = "get_payment_status"
    description = "Check the payment status, total amount charged, transaction ID, and payment method for a specific booking."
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
        booking_id, err_res = await resolve_booking_id(args, user_context, authorization)
        if err_res:
            return err_res

        res = await api_client.request(
            method="GET",
            path=f"/api/bookings/{booking_id}",
            authorization=authorization,
            user_context=user_context,
        )

        if not res.get("success"):
            return res

        b_data = res.get("data", {})
        return {
            "success": True,
            "bookingId": b_data.get("id"),
            "bookingReference": b_data.get("bookingReference"),
            "status": b_data.get("status"),
            "amount": b_data.get("amount"),
            "createdAt": b_data.get("createdAt"),
        }

class GetRefundStatusTool(BaseSmartParkTool):
    name = "get_refund_status"
    description = "Check whether a cancelled booking was refunded, the refund amount credited to wallet, and any cancellation penalty fees deducted."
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
        booking_id, err_res = await resolve_booking_id(args, user_context, authorization)
        if err_res:
            return err_res

        res = await api_client.request(
            method="GET",
            path=f"/api/bookings/{booking_id}",
            authorization=authorization,
            user_context=user_context,
        )

        if not res.get("success"):
            return res

        b_data = res.get("data", {})
        status = b_data.get("status")
        cancellation_fee = b_data.get("cancellationFee")
        amount = b_data.get("amount", 0)

        refund_amount = 0.0
        if status == "CANCELLED":
            if cancellation_fee is not None:
                refund_amount = max(0.0, float(amount) - float(cancellation_fee))
            else:
                refund_amount = float(amount)

        return {
            "success": True,
            "bookingId": b_data.get("id"),
            "bookingReference": b_data.get("bookingReference"),
            "bookingStatus": status,
            "originalAmount": amount,
            "cancellationFee": cancellation_fee,
            "refundAmount": refund_amount,
            "isRefunded": status == "CANCELLED",
        }
