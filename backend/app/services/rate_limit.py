"""Failed-login limiter: 5 failures per IP + email in 15 minutes, then 429.

In memory: Contextly runs as one process. A restart forgets the counters, which is
acceptable for this limit. Move it to Postgres or Redis before running several workers.
"""

import time
from collections import deque
from dataclasses import dataclass, field
from threading import Lock


@dataclass
class LoginLimiter:
    max_failures: int = 5
    window_seconds: int = 15 * 60
    _failures: dict[tuple[str, str], deque[float]] = field(default_factory=dict)
    _lock: Lock = field(default_factory=Lock)

    def _recent(self, key: tuple[str, str], now: float) -> deque[float]:
        q = self._failures.setdefault(key, deque())
        while q and q[0] <= now - self.window_seconds:
            q.popleft()
        return q

    def retry_after(self, ip: str, email: str) -> int:
        """Seconds to wait, or 0 when a new attempt is allowed."""
        now = time.time()
        with self._lock:
            q = self._recent((ip, email), now)
            if len(q) < self.max_failures:
                return 0
            return max(1, int(q[0] + self.window_seconds - now) + 1)

    def record_failure(self, ip: str, email: str) -> None:
        now = time.time()
        with self._lock:
            self._recent((ip, email), now).append(now)
            if len(self._failures) > 10_000:  # bound memory under a flood of new keys
                for k in [k for k, v in self._failures.items() if not v][:5_000]:
                    del self._failures[k]

    def reset(self, ip: str, email: str) -> None:
        with self._lock:
            self._failures.pop((ip, email), None)
