import time
import uuid
import hashlib
import json
import logging
from typing import Dict, Any, Optional, Tuple

logger = logging.getLogger("smartpark-confirmation-engine")

# In-memory storage fallback for confirmation contexts
_LOCAL_CONFIRMATION_STORE: Dict[str, Dict[str, Any]] = {}

class ConfirmationStateMachine:
    """
    State machine governing explicit user confirmation for high-risk operations.
    States: NONE -> PENDING_CONFIRMATION -> CONFIRMED -> EXECUTING -> COMPLETED / FAILED / EXPIRED.
    """
    CONFIRMATION_TTL_SECONDS = 300  # 5 minutes

    @classmethod
    def create_pending_context(
        cls,
        user_id: int,
        action: str,
        resource_id: str,
        params: Dict[str, Any]
    ) -> Dict[str, Any]:
        conf_id = f"conf_{uuid.uuid4().hex[:10]}"
        now = time.time()
        
        # Calculate request hash for parameter integrity
        param_str = json.dumps(params, sort_keys=True)
        req_hash = hashlib.sha256(f"{user_id}:{action}:{resource_id}:{param_str}".encode()).hexdigest()[:16]
        idempotency_key = f"idem_{action}_{resource_id}_{int(now)}"

        context = {
            "confirmationId": conf_id,
            "userId": int(user_id),
            "action": action,
            "resourceId": str(resource_id),
            "requestHash": req_hash,
            "idempotencyKey": idempotency_key,
            "params": params,
            "createdAt": now,
            "expiresAt": now + cls.CONFIRMATION_TTL_SECONDS,
            "state": "PENDING_CONFIRMATION",
        }

        # Save to store
        store_key = f"confirm:{user_id}:{action}"
        _LOCAL_CONFIRMATION_STORE[store_key] = context
        return context

    @classmethod
    def get_pending_context(cls, user_id: int, action: str) -> Optional[Dict[str, Any]]:
        store_key = f"confirm:{user_id}:{action}"
        context = _LOCAL_CONFIRMATION_STORE.get(store_key)
        if not context:
            return None

        # Check expiration
        if time.time() > context["expiresAt"]:
            context["state"] = "EXPIRED"
            _LOCAL_CONFIRMATION_STORE.pop(store_key, None)
            return None

        return context

    @classmethod
    def get_latest_pending_for_user(cls, user_id: int) -> Optional[Dict[str, Any]]:
        prefix = f"confirm:{int(user_id)}:"
        matches = []
        for key, ctx in list(_LOCAL_CONFIRMATION_STORE.items()):
            if key.startswith(prefix):
                if time.time() > ctx["expiresAt"]:
                    ctx["state"] = "EXPIRED"
                    _LOCAL_CONFIRMATION_STORE.pop(key, None)
                else:
                    matches.append(ctx)
        if not matches:
            return None
        matches.sort(key=lambda c: c.get("createdAt", 0), reverse=True)
        return matches[0]

    @classmethod
    def transition_confirmation(
        cls,
        user_id: int,
        action: str,
        user_response: str
    ) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        """
        Validates user affirmative or negative response against active pending context.
        Returns (is_confirmed, updated_state, context).
        """
        context = cls.get_pending_context(user_id, action)
        if not context:
            return False, "NONE", None

        resp = user_response.strip().lower()

        if any(w in resp for w in ["confirm", "proceed", "do it", "approved", "go ahead"]) or resp.startswith("yes") or resp == "y":
            context["state"] = "CONFIRMED"
            return True, "CONFIRMED", context
        elif any(w in resp for w in ["no", "abort", "stop", "don't", "dont", "nevermind", "deny"]) or (resp.startswith("cancel") and "yes" not in resp):
            context["state"] = "FAILED"
            store_key = f"confirm:{user_id}:{action}"
            _LOCAL_CONFIRMATION_STORE.pop(store_key, None)
            return False, "FAILED", context
        else:
            return False, "PENDING_CONFIRMATION", context

    @classmethod
    def mark_completed(cls, user_id: int, action: str):
        store_key = f"confirm:{user_id}:{action}"
        if store_key in _LOCAL_CONFIRMATION_STORE:
            _LOCAL_CONFIRMATION_STORE[store_key]["state"] = "COMPLETED"
            _LOCAL_CONFIRMATION_STORE.pop(store_key, None)
