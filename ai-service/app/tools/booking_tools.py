from typing import Dict, Any, Optional, Tuple
from pydantic import BaseModel, Field
from app.tools.base import BaseSmartParkTool
from app.tools.client import api_client

async def resolve_booking_id(
    args: Dict[str, Any],
    user_context: Dict[str, Any],
    authorization: Optional[str] = None,
    allowed_statuses: Optional[list] = None,
) -> Tuple[Optional[int], Optional[Dict[str, Any]]]:
    """
    Resolves a numeric booking ID from `booking_id`, `booking_reference` (e.g. BKG-9801-8120),
    or spot title in `query` by inspecting /api/bookings/my when needed.
    """
    raw_id = args.get("booking_id") or args.get("bookingId")
    booking_ref = (args.get("booking_reference") or args.get("bookingReference") or "").strip()
    spot_query = (args.get("query") or args.get("spot_name") or args.get("title") or "").strip()

    if raw_id is not None:
        cleaned = str(raw_id).strip().lstrip("#")
        if cleaned.isdigit():
            return int(cleaned), None
        if not booking_ref and cleaned:
            booking_ref = cleaned

    if not booking_ref and not spot_query:
        return None, {
            "success": False,
            "statusCode": 400,
            "message": "Please provide a booking ID, booking reference (e.g. BKG-9801-8120), or parking spot name.",
        }

    my_res = await api_client.request(
        method="GET",
        path="/api/bookings/my",
        authorization=authorization,
        user_context=user_context,
    )
    if not my_res.get("success"):
        return None, my_res

    bookings = my_res.get("data") if isinstance(my_res.get("data"), list) else []

    if booking_ref and booking_ref.lower() in ("latest", "recent", "most recent", "newest", "last"):
        spot_query = "latest"
        booking_ref = ""

    if booking_ref:
        matches = [
            b for b in bookings
            if str(b.get("bookingReference", "")).strip().lower() == booking_ref.lower()
        ]
        if len(matches) == 1:
            return int(matches[0]["id"]), None
        return None, {
            "success": False,
            "statusCode": 404,
            "message": f"No booking found with reference '{booking_ref}'.",
        }

    # Resolve "latest" / "recent" booking (bookings from /api/bookings/my are ordered createdAt DESC)
    if spot_query.lower() in ("latest", "recent", "most recent", "newest", "last", "latest booking"):
        candidates = bookings
        if allowed_statuses:
            status_filtered = [b for b in bookings if str(b.get("status", "")).upper() in allowed_statuses]
            if status_filtered:
                candidates = status_filtered
        if candidates:
            return int(candidates[0]["id"]), None
        return None, {
            "success": False,
            "statusCode": 404,
            "message": "You have no active or upcoming bookings to act on.",
        }

    # Match by parking spot title / address
    matches = [
        b for b in bookings
        if spot_query.lower() in str(b.get("parkingSpotTitle", "")).lower()
        or spot_query.lower() in str((b.get("parkingSpot") or {}).get("title", "")).lower()
    ]
    if allowed_statuses:
        status_filtered = [b for b in matches if str(b.get("status", "")).upper() in allowed_statuses]
        if status_filtered:
            matches = status_filtered

    if len(matches) == 1:
        return int(matches[0]["id"]), None
    if len(matches) > 1:
        opts = ", ".join([f"{b.get('bookingReference', '#' + str(b.get('id')))} ({b.get('status')})" for b in matches[:5]])
        return None, {
            "success": False,
            "statusCode": 400,
            "message": f"Multiple bookings found for '{spot_query}': {opts}. Please specify the exact booking reference.",
        }

    return None, {
        "success": False,
        "statusCode": 404,
        "message": f"No booking found matching '{spot_query}'.",
    }

class GetBookingInput(BaseModel):
    booking_id: int = Field(..., description="Unique numeric ID of the booking")

class GetBookingTool(BaseSmartParkTool):
    name = "get_booking"
    description = "Fetch detailed status, start/end times, parking spot address, vehicle info, and payment amount for a specific booking."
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

        return await api_client.request(
            method="GET",
            path=f"/api/bookings/{booking_id}",
            authorization=authorization,
            user_context=user_context,
        )

class ListUserBookingsTool(BaseSmartParkTool):
    name = "list_user_bookings"
    description = "List all parking reservations (upcoming, active, completed, cancelled) for the authenticated driver."
    risk_level = "LOW"
    is_mutation = False
    allowed_roles = ["DRIVER", "ADMIN"]

    async def execute(
        self,
        args: Dict[str, Any],
        user_context: Dict[str, Any],
        authorization: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        return await api_client.request(
            method="GET",
            path="/api/bookings/my",
            authorization=authorization,
            user_context=user_context,
        )

class CreateBookingInput(BaseModel):
    parking_spot_id: int = Field(..., description="ID of the parking spot to book")
    start_time: str = Field(..., description="Start ISO-8601 timestamp e.g. 2026-10-07T10:00:00Z")
    end_time: str = Field(..., description="End ISO-8601 timestamp e.g. 2026-10-07T12:00:00Z")
    vehicle_number: Optional[str] = Field(None, description="Vehicle registration plate number")
    vehicle_type: Optional[str] = Field("CAR", description="Vehicle type: CAR, SUV, BIKE, EV")

class CreateBookingTool(BaseSmartParkTool):
    name = "create_booking"
    description = "Reserve a parking space for a specific time range. Acquires spot-level lock and reserves slot."
    risk_level = "MEDIUM"
    is_mutation = True
    idempotent = True
    allowed_roles = ["DRIVER"]

    async def execute(
        self,
        args: Dict[str, Any],
        user_context: Dict[str, Any],
        authorization: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        spot_id = (
            args.get("parking_spot_id")
            or args.get("parkingSpotId")
            or args.get("parking_id")
            or args.get("parkingId")
        )

        # Auto-resolve spot ID from spot name/query when numeric ID wasn't provided
        if not spot_id:
            spot_query = (args.get("query") or args.get("spot_name") or args.get("title") or "").strip()
            if spot_query:
                search_res = await api_client.request(
                    method="GET",
                    path="/api/parking/nearby",
                    params={"query": spot_query},
                    authorization=authorization,
                    user_context=user_context,
                )
                spots = search_res.get("data") if isinstance(search_res.get("data"), list) else []
                exact = [s for s in spots if str(s.get("title", "")).strip().lower() == spot_query.lower()]
                if len(exact) == 1:
                    spot_id = exact[0].get("id")
                elif len(spots) == 1:
                    spot_id = spots[0].get("id")
                elif len(spots) > 1:
                    options = ", ".join([f"#{s.get('id')} {s.get('title')}" for s in spots[:5]])
                    return {
                        "success": False,
                        "statusCode": 400,
                        "message": f"Multiple spots matched '{spot_query}': {options}. Please specify which Spot ID to book.",
                    }

        if not spot_id:
            return {
                "success": False,
                "statusCode": 400,
                "message": "Could not identify the parking spot ID. Please specify the parking spot name or Spot ID.",
            }

        start_time = args.get("start_time") or args.get("startTime")
        end_time = args.get("end_time") or args.get("endTime")
        if not start_time or not end_time:
            return {
                "success": False,
                "statusCode": 400,
                "message": "start_time and end_time are required to create a booking.",
            }

        body = {
            "parkingSpotId": spot_id,
            "startTime": start_time,
            "endTime": end_time,
            "vehicleNumber": args.get("vehicle_number") or args.get("vehicleNumber") or "DL 01 AB 1234",
            "vehicleType": args.get("vehicle_type") or args.get("vehicleType") or "CAR",
        }

        return await api_client.request(
            method="POST",
            path="/api/bookings",
            json_data=body,
            authorization=authorization,
            user_context=user_context,
            idempotency_key=idempotency_key,
        )

class CancelBookingInput(BaseModel):
    booking_id: int = Field(..., description="Unique numeric ID of the booking to cancel")

class CancelBookingTool(BaseSmartParkTool):
    name = "cancel_booking"
    description = "Cancel an existing confirmed booking and automatically calculate/credit eligible wallet refund based on policy."
    risk_level = "HIGH"
    is_mutation = True
    idempotent = True
    allowed_roles = ["DRIVER", "ADMIN"]

    async def execute(
        self,
        args: Dict[str, Any],
        user_context: Dict[str, Any],
        authorization: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        booking_id, err_res = await resolve_booking_id(
            args,
            user_context,
            authorization,
            allowed_statuses=["CONFIRMED", "ACTIVE", "PAYMENT_PENDING", "PENDING"],
        )
        if err_res:
            return err_res

        return await api_client.request(
            method="POST",
            path=f"/api/bookings/{booking_id}/cancel",
            authorization=authorization,
            user_context=user_context,
            idempotency_key=idempotency_key,
        )

class ExtendBookingInput(BaseModel):
    booking_id: int = Field(..., description="Unique numeric ID of the booking")
    hours: int = Field(1, ge=1, le=24, description="Additional hours requested for extension")

class ExtendBookingTool(BaseSmartParkTool):
    name = "extend_booking"
    description = "Submit an extension request for an active booking to the space owner."
    risk_level = "MEDIUM"
    is_mutation = True
    idempotent = True
    allowed_roles = ["DRIVER"]

    async def execute(
        self,
        args: Dict[str, Any],
        user_context: Dict[str, Any],
        authorization: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        booking_id, err_res = await resolve_booking_id(
            args,
            user_context,
            authorization,
            allowed_statuses=["CONFIRMED", "ACTIVE"],
        )
        if err_res:
            return err_res

        hours = args.get("hours") or 1
        return await api_client.request(
            method="POST",
            path=f"/api/bookings/{booking_id}/extend",
            params={"hours": hours},
            authorization=authorization,
            user_context=user_context,
            idempotency_key=idempotency_key,
        )
