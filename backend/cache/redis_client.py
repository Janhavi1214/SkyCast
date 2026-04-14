import redis
import os
import logging

log = logging.getLogger(__name__)
_client = None


def _get_client() -> redis.Redis:
    global _client
    if _client is None:
        _client = redis.Redis.from_url(
            os.getenv("REDIS_URL", "redis://localhost:6379/0"),
            decode_responses=True,
            socket_connect_timeout=3,
            socket_timeout=3,
        )
    return _client


def get_cached(key: str) -> str | None:
    try:
        return _get_client().get(key)
    except Exception as e:
        log.warning("Redis GET failed: %s", e)
        return None


def set_cached(key: str, value: str, ttl: int = 300) -> bool:
    try:
        _get_client().setex(key, ttl, value)
        return True
    except Exception as e:
        log.warning("Redis SET failed: %s", e)
        return False


def delete_cached(key: str) -> bool:
    try:
        _get_client().delete(key)
        return True
    except Exception as e:
        log.warning("Redis DEL failed: %s", e)
        return False


def flush_city(city: str):
    """Clears all cached keys for a given city."""
    try:
        pattern = f"*:{city.lower().replace(' ', '_')}*"
        keys = _get_client().keys(pattern)
        if keys:
            _get_client().delete(*keys)
            log.info("Flushed %d keys for city=%s", len(keys), city)
    except Exception as e:
        log.warning("Redis FLUSH failed: %s", e)
