from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from pydantic import BaseModel

class BaseSmartParkTool(ABC):
    """
    Base class for all SmartPark typed operational tools.
    """
    name: str
    description: str
    risk_level: str = "LOW"  # LOW, MEDIUM, HIGH
    is_mutation: bool = False
    idempotent: bool = True
    allowed_roles: List[str] = ["DRIVER", "OWNER", "ADMIN"]

    @abstractmethod
    async def execute(
        self,
        args: Dict[str, Any],
        user_context: Dict[str, Any],
        authorization: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Executes the tool against the backend with authorization and input validation."""
        pass
