from typing import Dict, Any, Tuple
from app.tools import get_tool

class RiskEngine:
    """
    Deterministic risk classification engine.
    Assigns LOW, MEDIUM, or HIGH risk to operations and enforces confirmation requirements.
    """
    HIGH_RISK_TOOLS = {"cancel_booking"}
    MEDIUM_RISK_TOOLS = {"create_booking", "extend_booking", "create_support_ticket"}

    @classmethod
    def evaluate_risk(cls, tool_name: str, args: Dict[str, Any]) -> Tuple[str, bool]:
        """
        Returns (risk_level, requires_confirmation).
        """
        if tool_name in cls.HIGH_RISK_TOOLS:
            return "HIGH", True
        elif tool_name in cls.MEDIUM_RISK_TOOLS:
            return "MEDIUM", False
        else:
            return "LOW", False
