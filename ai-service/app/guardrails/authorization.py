import logging
from typing import Dict, Any, Tuple
from app.tools import get_tool

logger = logging.getLogger("smartpark-auth-guard")

class AuthorizationGuard:
    """
    Pre-flight deterministic authorization & RBAC guard.
    Acts as an initial client-side safety gate before the request hits the authoritative Node.js backend.
    """
    @staticmethod
    def check_tool_authorization(
        tool_name: str,
        user_context: Dict[str, Any],
        tool_args: Dict[str, Any]
    ) -> Tuple[bool, str]:
        user_role = str(user_context.get("role", "DRIVER")).upper()
        user_id = user_context.get("id")

        tool = get_tool(tool_name)
        if not tool:
            return False, f"Unrecognized tool: {tool_name}"

        # 1. Role-Based Access Control (RBAC)
        if user_role not in tool.allowed_roles:
            logger.warning(f"RBAC Violation: User role '{user_role}' attempted to execute tool '{tool_name}' (Allowed: {tool.allowed_roles})")
            return False, f"Access Denied: Your account role ({user_role}) does not have permission to execute {tool_name}."

        # 2. Prevent Owner-specific operations from Driver role
        if tool_name == "get_owner_parking" and user_role != "OWNER" and user_role != "ADMIN":
            return False, "Access Denied: Listing management is restricted to Space Owners."

        # 3. Target User Cross-Access Check
        target_user_id = tool_args.get("userId") or tool_args.get("user_id")
        if target_user_id and int(target_user_id) != int(user_id) and user_role != "ADMIN":
            logger.warning(f"Security Alert: Cross-user access attempt by User {user_id} targeting User {target_user_id}")
            return False, "Access Denied: You cannot inspect or modify resources belonging to another user."

        return True, "Authorized"
