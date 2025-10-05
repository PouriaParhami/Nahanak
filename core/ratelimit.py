import time
from functools import wraps
from django.core.cache import cache
from django.http import HttpResponse, JsonResponse

def _client_ip(request):
    return request.META.get("REMOTE_ADDR", "")[:45]

def _bucket_key(scope, ip):
    return f"rl:{scope}:{ip}"

def check_rate_limit(request, *, scope, limit=5, window=60, block=300):
    ip = _client_ip(request)
    key = _bucket_key(scope, ip)
    now = time.time()

    data = cache.get(key) or {"hits": [], "blocked_until": 0}

    if data.get("blocked_until", 0) > now:
        retry_after = int(data["blocked_until"] - now)
        return HttpResponse(status=429, headers={"Retry-After": str(retry_after)})

    data["hits"] = [t for t in data.get("hits", []) if now - t < window]
    data["hits"].append(now)

    if len(data["hits"]) > limit:
        data["blocked_until"] = now + block
        cache.set(key, data, timeout=max(window, block))
        return HttpResponse(status=429, headers={"Retry-After": str(block)})

    cache.set(key, data, timeout=window)
    return None

def rate_limit(scope, limit=5, window=60, block=300, json=False):
    def deco(viewfunc):
        @wraps(viewfunc)
        def _wrapped(request, *args, **kwargs):
            if request.method.upper() == "POST":
                resp = check_rate_limit(request, scope=scope, limit=limit, window=window, block=block)
                if resp is not None:
                    if json:
                        return JsonResponse({"ok": False, "error": "Too many attempts. Please try later."}, status=429)
                    return resp
            return viewfunc(request, *args, **kwargs)
        return _wrapped
    return deco
