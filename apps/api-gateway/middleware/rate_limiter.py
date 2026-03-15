import time

from fastapi import HTTPException, Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

DEFAULT_LIMIT = 100
DEFAULT_WINDOW = 60
ASR_STREAM_LIMIT = 20
UPLOAD_LIMIT = 10
RATELIMIT_KEY_PREFIX = "ratelimit:"

# Endpoint groups for different limits
ENDPOINT_GROUPS: dict[str, tuple[int, int]] = {
    "default": (DEFAULT_LIMIT, DEFAULT_WINDOW),
    "asr_stream": (ASR_STREAM_LIMIT, DEFAULT_WINDOW),
    "upload": (UPLOAD_LIMIT, DEFAULT_WINDOW),
}


def get_endpoint_group(path: str) -> str:
    if "/api/ingest" in path and ("upload" in path or "ws" in path.lower()):
        return "upload"
    if "asr" in path.lower() or "stream" in path.lower():
        return "asr_stream"
    return "default"


def _get_user_id_from_request(request: Request) -> str:
    """Extract user_id from JWT if present, else use client IP."""
    auth = request.headers.get("Authorization")
    if auth and auth.startswith("Bearer "):
        try:
            from auth.jwt_handler import verify_access_token
            payload = verify_access_token(auth[7:])
            return payload.sub
        except Exception:
            pass
    return f"ip:{request.client.host}" if request.client else "anon"


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, redis_client=None):
        super().__init__(app)
        self._redis = redis_client

    async def dispatch(self, request: Request, call_next) -> Response:
        redis = getattr(request.app.state, "redis", None) or self._redis
        if not redis:
            return await call_next(request)
        user_id = _get_user_id_from_request(request)

        endpoint_group = get_endpoint_group(request.url.path)
        limit, window = ENDPOINT_GROUPS.get(endpoint_group, (DEFAULT_LIMIT, DEFAULT_WINDOW))
        key = f"{RATELIMIT_KEY_PREFIX}{user_id}:{endpoint_group}"
        now = time.time()
        window_start = now - window

        pipe = redis.pipeline()
        pipe.zremrangebyscore(key, 0, window_start)
        pipe.zadd(key, {str(now): now})
        pipe.zcard(key)
        pipe.expire(key, window)
        results = await pipe.execute()
        count = results[2] if isinstance(results[2], int) else int(results[2])

        if count > limit:
            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded",
                headers={
                    "Retry-After": str(window),
                    "X-RateLimit-Limit": str(limit),
                    "X-RateLimit-Remaining": str(max(0, limit - count)),
                },
            )

        response = await call_next(request)
        remaining = max(0, limit - count)
        response.headers["X-RateLimit-Limit"] = str(limit)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        return response
