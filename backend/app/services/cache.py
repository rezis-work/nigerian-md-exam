"""
Optional Fly.io Upstash Redis cache helper with graceful no-op fallback when
REDIS_URL is not configured.
"""
import json
import logging
from typing import Any, Optional

from app.config import get_settings

logger = logging.getLogger(__name__)


class RedisCacheService:
    def __init__(self) -> None:
        self._client = None

    @property
    def is_configured(self) -> bool:
        return bool(get_settings().redis_url)

    def _get_client(self):
        if self._client is None and self.is_configured:
            import redis

            self._client = redis.from_url(
                get_settings().redis_url,
                decode_responses=True,
                socket_connect_timeout=3,
                socket_timeout=3,
            )
        return self._client

    def get_json(self, key: str) -> Optional[Any]:
        if not self.is_configured:
            return None
        try:
            raw = self._get_client().get(key)
            return json.loads(raw) if raw else None
        except Exception as exc:
            logger.debug("Redis get failed for %s: %s", key, exc)
            return None

    def set_json(self, key: str, value: Any, ttl_seconds: int = 120) -> None:
        if not self.is_configured:
            return
        try:
            self._get_client().setex(key, ttl_seconds, json.dumps(value))
        except Exception as exc:
            logger.debug("Redis set failed for %s: %s", key, exc)

    def delete(self, key: str) -> None:
        if not self.is_configured:
            return
        try:
            self._get_client().delete(key)
        except Exception:
            pass

    def status(self) -> str:
        if not self.is_configured:
            return "not_configured"
        try:
            return "connected" if self._get_client().ping() else "error"
        except Exception:
            return "disconnected"


redis_cache = RedisCacheService()
