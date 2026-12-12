import math
import threading
import time

from django.http import JsonResponse

# Страницы документации не тратят лимит, иначе Swagger UI сразу получает 429.
EXCLUDED_PREFIXES = ("/api/docs", "/api/schema")
MAX_REQUESTS = 5
WINDOW_SEC = 60


class RateLimitMiddleware:
    """429 TOO MANY REQUESTS: не больше MAX_REQUESTS за WINDOW_SEC секунд с одного IP."""

    def __init__(self, get_response):
        self.get_response = get_response
        self._hits = {}
        self._lock = threading.Lock()

    def __call__(self, request):
        if request.path.startswith("/api") and not request.path.startswith(EXCLUDED_PREFIXES):
            retry_after = self._check(request.META.get("REMOTE_ADDR", "unknown"))
            if retry_after is not None:
                print(f"429 {request.path} retry_after={retry_after}")
                response = JsonResponse(
                    {
                        "error": {
                            "code": "TOO_MANY_REQUESTS",
                            "message": f"Слишком много запросов. Лимит: {MAX_REQUESTS} за {WINDOW_SEC} секунд",
                            "retry_after": retry_after,
                        }
                    },
                    status=429,
                    json_dumps_params={"ensure_ascii": False},
                )
                response["Retry-After"] = str(retry_after)
                return response
        return self.get_response(request)

    def _check(self, key):
        now = time.monotonic()
        with self._lock:
            hits = self._hits.setdefault(key, [])
            cutoff = now - WINDOW_SEC
            while hits and hits[0] < cutoff:
                hits.pop(0)
            if len(hits) >= MAX_REQUESTS:
                return max(1, math.ceil(WINDOW_SEC - (now - hits[0])))
            hits.append(now)
            return None
