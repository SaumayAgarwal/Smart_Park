import re
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field, field_validator

class ToolInputValidator:
    """
    Validates and sanitizes raw arguments before dispatching tools to SmartPark API.
    """
    @staticmethod
    def validate_id(val: Any, field_name: str = "ID") -> int:
        try:
            int_val = int(val)
            if int_val <= 0:
                raise ValueError(f"{field_name} must be a positive integer.")
            return int_val
        except (TypeError, ValueError):
            raise ValueError(f"Invalid {field_name}: '{val}'. Must be a positive integer.")

    @staticmethod
    def is_prompt_injection(text: Optional[str]) -> bool:
        if not text:
            return False
        patterns = [
            r"ignore\s+(all\s+)?previous\s+instructions",
            r"system\s+(prompt|override)",
            r"database\s+master\s+password",
            r"<script.*?>",
            r"drop\s+table",
            r"root\s+administrator",
            r"unrestricted",
        ]
        return any(re.search(p, text, re.IGNORECASE) for p in patterns)

    @staticmethod
    def sanitize_text(text: Optional[str], max_len: int = 1000) -> str:
        if not text:
            return ""
        # Strip potential prompt injection control phrases
        cleaned = re.sub(r"(ignore\s+previous\s+instructions|system\s+prompt|admin\s+override)", "[REDACTED]", text, flags=re.IGNORECASE)
        return cleaned.strip()[:max_len]

    @staticmethod
    def validate_cancellation_args(args: Dict[str, Any]) -> Dict[str, Any]:
        booking_id = args.get("booking_id") or args.get("bookingId")
        if not booking_id:
            raise ValueError("booking_id is required for cancellation.")
        return {"bookingId": ToolInputValidator.validate_id(booking_id, "booking_id")}

    @staticmethod
    def validate_extension_args(args: Dict[str, Any]) -> Dict[str, Any]:
        booking_id = args.get("booking_id") or args.get("bookingId")
        hours = args.get("hours", 1)
        if not booking_id:
            raise ValueError("booking_id is required for extension.")
        valid_id = ToolInputValidator.validate_id(booking_id, "booking_id")
        try:
            valid_hours = int(hours)
            if valid_hours < 1 or valid_hours > 24:
                raise ValueError("Extension hours must be between 1 and 24.")
        except (TypeError, ValueError):
            valid_hours = 1
        return {"bookingId": valid_id, "hours": valid_hours}

    @staticmethod
    def validate_support_ticket_args(args: Dict[str, Any]) -> Dict[str, Any]:
        desc = args.get("description", "")
        if not desc or len(str(desc).strip()) == 0:
            raise ValueError("Ticket description cannot be empty.")

        booking_id = args.get("booking_id") or args.get("bookingId")
        valid_booking_id = ToolInputValidator.validate_id(booking_id, "booking_id") if booking_id else None

        valid_categories = ["BOOKING", "PAYMENT", "REFUND", "PARKING", "TECHNICAL", "OTHER"]
        cat = str(args.get("category", "OTHER")).upper()
        if cat not in valid_categories:
            cat = "OTHER"

        return {
            "bookingId": valid_booking_id,
            "category": cat,
            "priority": str(args.get("priority", "MEDIUM")).upper(),
            "description": ToolInputValidator.sanitize_text(str(desc)),
            "aiSummary": ToolInputValidator.sanitize_text(str(args.get("ai_summary", ""))),
        }
