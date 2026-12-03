import logging
from typing import Dict, Any, Tuple, Optional

logger = logging.getLogger("smartpark-result-validator")

class ResultValidator:
    """
    Generic ResultValidator ensuring the LLM never claims an action succeeded
    unless the backend response explicitly confirms the state transition.
    """
    @classmethod
    def validate(
        cls,
        tool_name: str,
        tool_result: Dict[str, Any],
        expected_args: Optional[Dict[str, Any]] = None
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Returns (is_valid, validation_message, extracted_metrics).
        """
        if not tool_result:
            return False, "Empty tool result received from backend.", {}

        if not tool_result.get("success", False):
            err_msg = tool_result.get("message") or "Backend operation failed."
            return False, f"Operation failed: {err_msg}", {}

        data = tool_result.get("data", {})
        if isinstance(data, list):
            data = data[0] if (len(data) > 0 and isinstance(data[0], dict)) else {}
        elif not isinstance(data, dict):
            data = {}
        expected_args = expected_args or {}

        # 1. Validate cancel_booking
        if tool_name == "cancel_booking":
            return cls.validate_cancel_booking(data, expected_args)

        # 2. Validate create_booking
        elif tool_name == "create_booking":
            return cls.validate_create_booking(data)

        # 3. Validate extend_booking
        elif tool_name == "extend_booking":
            return cls.validate_extend_booking(data)

        # 4. Validate create_support_ticket
        elif tool_name == "create_support_ticket":
            return cls.validate_create_support_ticket(data)

        # 5. Read-only / Query tools (default pass if success == True)
        return True, "Tool result verified.", data

    @staticmethod
    def validate_cancel_booking(data: Dict[str, Any], expected_args: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        status = str(data.get("status", "")).upper()
        if status != "CANCELLED":
            return False, f"Invalid state transition: Expected status 'CANCELLED', received '{status}'.", {}

        expected_id = expected_args.get("bookingId") or expected_args.get("booking_id")
        returned_id = data.get("id") or data.get("bookingId")
        if expected_id and returned_id and int(expected_id) != int(returned_id):
            return False, f"Resource mismatch: Expected booking ID {expected_id}, but cancelled ID {returned_id}.", {}

        metrics = {
            "bookingId": returned_id,
            "status": "CANCELLED",
            "refundAmount": data.get("refundAmount", data.get("amount")),
            "cancellationFee": data.get("cancellationFee", 0.0),
        }
        return True, "Cancellation verified and refund processed.", metrics

    @staticmethod
    def validate_create_booking(data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        status = str(data.get("status", "")).upper()
        valid_statuses = ["PENDING", "PAYMENT_PENDING", "CONFIRMED"]
        if status not in valid_statuses:
            return False, f"Invalid booking creation status: '{status}'.", {}

        ref = data.get("bookingReference")
        if not ref:
            return False, "Booking created without a valid booking reference code.", {}

        return True, "Booking slot reserved successfully.", {"bookingReference": ref, "status": status}

    @staticmethod
    def validate_extend_booking(data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        status = str(data.get("status", "")).upper()
        if status != "EXTENSION_REQUESTED":
            return False, f"Expected status 'EXTENSION_REQUESTED', received '{status}'.", {}

        return True, "Extension request successfully submitted to space owner.", {"status": status}

    @staticmethod
    def validate_create_support_ticket(data: Dict[str, Any]) -> Tuple[bool, str, Dict[str, Any]]:
        ticket_id = data.get("id") or data.get("ticketId")
        if not ticket_id:
            return False, "Support ticket response missing ticket ID.", {}

        return True, "Support ticket logged successfully.", {"ticketId": ticket_id, "status": data.get("status", "OPEN")}
