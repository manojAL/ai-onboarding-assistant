"""Thread-safe in-memory sliding-window rate limiter for Flask routes."""

from collections import defaultdict, deque
from functools import wraps
import math
import threading
import time
from flask import jsonify, make_response, request
import config


class SlidingWindowRateLimiter:
    """Tracks request timestamps per (bucket, client_key) in a sliding window."""

    def __init__(self):
        self._hits = defaultdict(deque)
        self._lock = threading.Lock()

    def check(self, key, limit, window_seconds):
        now = time.monotonic()
        cutoff = now - window_seconds

        with self._lock:
            timestamps = self._hits[key]
            while timestamps and timestamps[0] <= cutoff:
                timestamps.popleft()

            if len(timestamps) >= limit:
                retry_after = max(1, math.ceil(timestamps[0] + window_seconds - now))
                return False, {
                    "limit": limit,
                    "remaining": 0,
                    "reset": retry_after,
                    "retry_after": retry_after,
                }

            timestamps.append(now)
            remaining = max(0, limit - len(timestamps))
            reset = max(1, math.ceil(timestamps[0] + window_seconds - now))
            return True, {
                "limit": limit,
                "remaining": remaining,
                "reset": reset,
                "retry_after": 0,
            }

    def reset(self):
        """Clear all tracked hits (useful in unit tests)."""
        with self._lock:
            self._hits.clear()


limiter = SlidingWindowRateLimiter()


def get_client_ip():
    """Extract client IP address, respecting X-Forwarded-For if present."""
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.remote_addr or "unknown"


def rate_limit(bucket_name):
    """Decorator enforcing per-IP sliding-window rate limits configured in config.py."""

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if not getattr(config, "RATE_LIMIT_ENABLED", True):
                return fn(*args, **kwargs)

            limit, window_seconds = config.RATE_LIMITS.get(
                bucket_name, config.RATE_LIMITS["default"]
            )
            client_key = f"{bucket_name}:{get_client_ip()}"
            allowed, meta = limiter.check(client_key, limit, window_seconds)

            if not allowed:
                retry_after = meta["retry_after"]
                resp = make_response(
                    jsonify(
                        {
                            "error": (
                                f"Rate limit exceeded. Please wait {retry_after} "
                                f"second{'s' if retry_after != 1 else ''} before trying again."
                            ),
                            "code": "RATE_LIMIT_EXCEEDED",
                            "retry_after": retry_after,
                        }
                    ),
                    429,
                )
                resp.headers["Retry-After"] = str(retry_after)
                resp.headers["X-RateLimit-Limit"] = str(meta["limit"])
                resp.headers["X-RateLimit-Remaining"] = "0"
                resp.headers["X-RateLimit-Reset"] = str(meta["reset"])
                return resp

            resp = make_response(fn(*args, **kwargs))
            resp.headers["X-RateLimit-Limit"] = str(meta["limit"])
            resp.headers["X-RateLimit-Remaining"] = str(meta["remaining"])
            resp.headers["X-RateLimit-Reset"] = str(meta["reset"])
            return resp

        return wrapper

    return decorator
