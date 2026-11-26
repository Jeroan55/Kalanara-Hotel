"""Rate limiting: how many requests one client may make in a time window.

File: backend/app/core/rate_limit.py

Protects against:
  - password guessing on staff login
  - booking spam (fake reservations that block real rooms)
  - guessing booking references on the public lookup

A "sliding window" per key: we remember the times of recent requests and
refuse new ones once the limit is reached, until the oldest falls out of
the window. Stored in memory, which is right for a single API container.
With several API containers you'd keep the counters in Redis instead.

Client IP: behind a reverse proxy (a deployment, see ADR-014), uvicorn would run with
--proxy-headers so request.client.host is the visitor's real address,
not the proxy's.
"""
import threading
import time
from collections import deque

from fastapi import Request

from app.core.errors import ApiError


class RateLimitedError(ApiError):
    status_code = 429
    code = "rate_limited"

    def __init__(self, retry_after: int) -> None:
        minutes = max(1, round(retry_after / 60))
        super().__init__(f"Too many attempts. Please wait about {minutes} minute{'s' if minutes > 1 else ''} and try again.")
        self.headers = {"Retry-After": str(retry_after)}  # standard HTTP header: seconds to wait


class SlidingWindowLimiter:
    def __init__(self) -> None:
        self._hits: dict[str, deque[float]] = {}
        self._lock = threading.Lock()  # FastAPI runs sync endpoints in several threads

    def _window(self, key: str, window: float, now: float) -> deque[float]:
        hits = self._hits.setdefault(key, deque())
        while hits and hits[0] <= now - window:
            hits.popleft()
        return hits

    def retry_after(self, key: str, limit: int, window: float) -> int | None:
        """Seconds until `key` may try again, or None if it's under the limit. Doesn't count a hit."""
        now = time.monotonic()
        with self._lock:
            hits = self._window(key, window, now)
            return max(1, int(hits[0] + window - now) + 1) if len(hits) >= limit else None

    def hit(self, key: str, window: float) -> None:
        now = time.monotonic()
        with self._lock:
            self._window(key, window, now).append(now)
            if len(self._hits) > 10_000:  # forget idle clients so memory can't grow forever
                for k in [k for k, v in self._hits.items() if not v]:
                    del self._hits[k]

    def try_hit(self, key: str, limit: int, window: float) -> int | None:
        """Check AND count in one locked step, so two simultaneous requests can't both
        squeeze through the last free slot. Returns seconds to wait, or None if allowed."""
        now = time.monotonic()
        with self._lock:
            hits = self._window(key, window, now)
            if len(hits) >= limit:
                return max(1, int(hits[0] + window - now) + 1)
            hits.append(now)
            return None

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


limiter = SlidingWindowLimiter()


def client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def rate_limit(name: str, limit: int, window_seconds: int):
    """FastAPI dependency: count every request and refuse once over the limit."""
    def dependency(request: Request) -> None:
        wait = limiter.try_hit(f"{name}:{client_ip(request)}", limit, window_seconds)
        if wait:
            raise RateLimitedError(wait)
    return dependency


# Limits in one place, so they're easy to review and adjust
LOGIN_FAILURES_PER_USER = (5, 15 * 60)     # 5 wrong passwords per username+IP per 15 min
LOGIN_ATTEMPTS_PER_IP = (20, 15 * 60)      # 20 login attempts per IP per 15 min (any usernames)
BOOKINGS_PER_IP = (10, 10 * 60)            # 10 reservation requests per IP per 10 min
LOOKUPS_PER_IP = (30, 10 * 60)             # 30 booking lookups per IP per 10 min
