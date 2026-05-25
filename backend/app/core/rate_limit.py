from collections import defaultdict, deque
from time import monotonic

from fastapi import Request

from app.core.config import settings
from app.core.errors import AppError


class InMemoryRateLimiter:
    def __init__(self) -> None:
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def check(self, request: Request) -> None:
        client = request.client.host if request.client else "anonymous"
        now = monotonic()
        window = 60.0
        bucket = self._hits[client]
        while bucket and now - bucket[0] > window:
            bucket.popleft()
        if len(bucket) >= settings.rate_limit_per_minute:
            raise AppError("Rate limit exceeded. Please slow down.", status_code=429)
        bucket.append(now)


rate_limiter = InMemoryRateLimiter()

