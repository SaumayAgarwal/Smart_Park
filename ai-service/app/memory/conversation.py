import json
import logging
from typing import Dict, Any, List, Optional
import redis
from app.config import settings

logger = logging.getLogger("smartpark-memory")

# In-memory fallback session store
_LOCAL_SESSION_STORE: Dict[str, Dict[str, Any]] = {}

class ConversationMemory:
    """
    Manages persistent conversation history and session context.
    Uses Redis when available with a graceful in-memory fallback.
    """
    SESSION_TTL_SECONDS = 86400  # 24 hours

    def __init__(self, redis_url: Optional[str] = None):
        self.redis_url = redis_url or settings.REDIS_URL
        self._redis_client = None
        self._init_redis()

    def _init_redis(self):
        try:
            self._redis_client = redis.Redis.from_url(
                self.redis_url,
                decode_responses=True,
                socket_timeout=2.0,
                socket_connect_timeout=2.0
            )
            # Test ping
            self._redis_client.ping()
            logger.info("Connected to Redis for conversation session memory.")
        except Exception as e:
            logger.warning(f"Redis unavailable for memory ({str(e)}). Using local in-memory session store.")
            self._redis_client = None

    def get_session(self, conversation_id: str) -> Dict[str, Any]:
        """Retrieves session state and message history."""
        if not conversation_id:
            return {"messages": [], "context": {}}

        key = f"chat:session:{conversation_id}"
        if self._redis_client:
            try:
                data = self._redis_client.get(key)
                if data:
                    return json.loads(data)
            except Exception as e:
                logger.warning(f"Redis get error: {str(e)}")

        return _LOCAL_SESSION_STORE.get(conversation_id, {"messages": [], "context": {}})

    def save_session(
        self,
        conversation_id: str,
        messages: List[Dict[str, str]],
        context: Optional[Dict[str, Any]] = None,
        ttl_seconds: Optional[int] = None
    ):
        """Persists message history and context state with TTL."""
        if not conversation_id:
            return

        ttl = ttl_seconds or self.SESSION_TTL_SECONDS
        payload = {
            "conversation_id": conversation_id,
            "messages": messages[-20:],  # Store up to last 20 messages
            "context": context or {},
        }
        json_str = json.dumps(payload)

        if self._redis_client:
            try:
                key = f"chat:session:{conversation_id}"
                self._redis_client.setex(key, ttl, json_str)
                return
            except Exception as e:
                logger.warning(f"Redis set error: {str(e)}")

        _LOCAL_SESSION_STORE[conversation_id] = payload

    def add_message(self, conversation_id: str, role: str, content: str):
        """Appends a single message to session history."""
        session = self.get_session(conversation_id)
        messages = session.get("messages", [])
        messages.append({"role": role, "content": content})
        self.save_session(conversation_id, messages, session.get("context", {}))

    def clear_session(self, conversation_id: str):
        """Deletes session data."""
        if self._redis_client:
            try:
                self._redis_client.delete(f"chat:session:{conversation_id}")
            except Exception:
                pass
        _LOCAL_SESSION_STORE.pop(conversation_id, None)

# Singleton memory store
conversation_memory = ConversationMemory()
