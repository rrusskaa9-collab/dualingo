import time
from collections import defaultdict, deque


WINDOW_SECONDS = 60
MAX_REQUESTS_PER_KEY = 90

_REQUEST_LOG = defaultdict(deque)


def _cleanup(now: float, key: str) -> None:
    queue = _REQUEST_LOG[key]
    while queue and now - queue[0] > WINDOW_SECONDS:
        queue.popleft()


def allow_request(key: str) -> bool:
    now = time.time()
    _cleanup(now, key)
    queue = _REQUEST_LOG[key]
    if len(queue) >= MAX_REQUESTS_PER_KEY:
        return False
    queue.append(now)
    return True

