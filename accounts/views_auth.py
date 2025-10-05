from django.contrib.auth.views import LoginView
from core.ratelimit import check_rate_limit

class RateLimitedLoginView(LoginView):
    template_name = "login.html"  # همان فایل فعلی‌ت

    def post(self, request, *args, **kwargs):
        resp = check_rate_limit(request, scope="login", limit=5, window=60, block=300)
        if resp is not None:
            return resp
        return super().post(request, *args, **kwargs)
