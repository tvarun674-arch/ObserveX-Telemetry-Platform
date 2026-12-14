"""Track per-service rolling latency, error rates and service-level alerts using a thread-safe event window."""

from collections import defaultdict, deque
from math import ceil, isfinite
from threading import Lock
from time import monotonic


class Monitor:
    def __init__(self, seconds=60, clock=monotonic):
        if seconds <= 0:
            raise ValueError("Invalid window")
        self.seconds, self.clock = seconds, clock
        self.events = defaultdict(deque)
        self.lock = Lock()

    def _window(self, service, now):
        queue = self.events[service]
        while queue and queue[0][0] <= now - self.seconds:
            queue.popleft()
        return queue

    def record(self, service, ms, failed=False):
        if not isfinite(ms) or ms < 0:
            raise ValueError("Invalid latency")
        with self.lock:
            now = self.clock()
            self._window(service, now).append((now, ms, bool(failed)))

    def report(self, service, target_ms=250, max_error=0.01):
        with self.lock:
            rows = list(self._window(service, self.clock()))
        if not rows:
            return {"count": 0, "state": "no data"}
        n = len(rows)
        p95 = sorted(row[1] for row in rows)[ceil(.95 * n) - 1]
        rate = sum(row[2] for row in rows) / n
        state = "alert" if p95 > target_ms or rate > max_error else "ok"
        return dict(count=n, p95_ms=p95, error_rate=rate, state=state)
