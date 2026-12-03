import httpx
import logging
from typing import Dict, Any, Optional
from app.config import settings

logger = logging.getLogger("smartpark-api-client")

def _strip_heavy_fields(obj: Any) -> Any:
    """Recursively strips oversized base64 image payloads so LLM prompts stay within token limits."""
    if isinstance(obj, list):
        return [_strip_heavy_fields(item) for item in obj]
    if isinstance(obj, dict):
        cleaned = {}
        for k, v in obj.items():
            if k == "imageUrl" and isinstance(v, str) and v.startswith("data:"):
                cleaned[k] = None
            else:
                cleaned[k] = _strip_heavy_fields(v)
        return cleaned
    return obj

class SmartParkApiClient:
    """
    Authenticated HTTP client for invoking SmartPark Node.js REST endpoints.
    Propagates caller's verified JWT, user context, and idempotency headers.
    """
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = (base_url or settings.SMARTPARK_BACKEND_URL).rstrip("/")
        self.timeout = settings.REQUEST_TIMEOUT_SECONDS

    async def request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
        authorization: Optional[str] = None,
        user_context: Optional[Dict[str, Any]] = None,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        headers: Dict[str, str] = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        if authorization:
            headers["Authorization"] = authorization if authorization.startswith("Bearer ") else f"Bearer {authorization}"

        if user_context:
            headers["X-User-Id"] = str(user_context.get("id", ""))
            headers["X-User-Role"] = str(user_context.get("role", "DRIVER"))

        if idempotency_key:
            headers["X-Idempotency-Key"] = str(idempotency_key)

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.request(
                    method=method.upper(),
                    url=url,
                    params=params,
                    json=json_data,
                    headers=headers,
                )

                try:
                    data = response.json()
                except Exception:
                    data = {"raw": response.text}

                return {
                    "success": response.is_success,
                    "statusCode": response.status_code,
                    "data": _strip_heavy_fields(data.get("data", data)),
                    "message": data.get("message", "Request completed"),
                }
        except httpx.TimeoutException:
            logger.warning(f"Timeout calling SmartPark API: {method} {path}")
            return {
                "success": False,
                "statusCode": 504,
                "message": "SmartPark backend request timed out. Please try again.",
                "error": "TIMEOUT",
            }
        except httpx.ConnectError:
            logger.warning(f"Connection error calling SmartPark API: {method} {path}")
            return {
                "success": False,
                "statusCode": 503,
                "message": "SmartPark backend service is currently unreachable.",
                "error": "CONNECTION_FAILED",
            }
        except Exception as e:
            logger.error(f"Unexpected error calling SmartPark API: {str(e)}", exc_info=True)
            return {
                "success": False,
                "statusCode": 500,
                "message": f"API request error: {str(e)}",
                "error": "INTERNAL_CLIENT_ERROR",
            }

api_client = SmartParkApiClient()
