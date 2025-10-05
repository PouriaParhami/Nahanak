from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.views.decorators.http import require_http_methods, require_POST
from django.http import JsonResponse

from .forms import RegisterForm, ProfileForm, StoredAccountForm
from .models import StoredAccount, AccountCategory

# Rate limiting
from django_ratelimit.decorators import ratelimit  # برای لاگین
from core.ratelimit import rate_limit              # برای register/reveal

from django.contrib.auth.views import LoginView
from django.utils.decorators import method_decorator

import json

# ----------------- Static pages -----------------
def home(request):
    return render(request, "home.html")

def about(request):
    return render(request, "about.html")

# ----------------- Auth: Register (rate-limited) -----------------
@rate_limit(scope="register", limit=5, window=60, block=300)
def register(request):
    if request.user.is_authenticated:
        return redirect("account_list")
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome! Your account has been created.")
            return redirect("profile")
    else:
        form = RegisterForm()
    return render(request, "auth/register.html", {"form": form})

# ----------------- Auth: Login (rate-limited via django_ratelimit) -----------------
@method_decorator(ratelimit(key='ip', rate='5/m', method='POST', block=True), name='dispatch')
class SafeLoginView(LoginView):
    template_name = "auth/login.html"

# ----------------- Profile -----------------
@login_required
def profile(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect("profile")
    else:
        form = ProfileForm(instance=request.user)
    return render(request, "profile.html", {"form": form})

# ----------------- Accounts: List (server-side q/category) -----------------
@login_required
def account_list(request):
    q   = (request.GET.get("q") or "").strip()
    cat = (request.GET.get("category") or "").strip()
    tags_csv = (request.GET.get("tags") or "").strip()

    def parse_csv(v):
        return sorted({p.strip() for p in v.split(",") if p.strip()}) if v else []

    selected_tags = parse_csv(tags_csv)

    qs = StoredAccount.objects.filter(owner=request.user).prefetch_related("tags")
    
    if q:
        qs = qs.filter(
            Q(label__icontains=q) |
            Q(username__icontains=q) |
            Q(address__icontains=q) |
            Q(description__icontains=q)
        )
    if cat:
        qs = qs.filter(category=cat)
    if selected_tags:
        qs = qs.filter(tags__name__in=selected_tags, tags__owner=request.user).distinct()

    # دسته‌ها از دیتای همین کاربر
    codes = StoredAccount.objects.filter(owner=request.user).values_list("category", flat=True).distinct()
    choice_map = dict(AccountCategory.choices)
    categories = [(code, choice_map.get(code, code)) for code in codes if code]

    # لیست تگ‌های موجود کاربر
    from .models import Tag
    all_tags = list(Tag.objects.filter(owner=request.user).values_list("name", flat=True))

    return render(request, "accounts/list.html", {
        "accounts": qs.order_by("-updated_at"),
        "q": q,
        "category": cat,
        "categories": categories,
        "tags": all_tags,                # برای پرکردن UI فیلتر
        "selected_tags": ",".join(selected_tags),
    })


# ----------------- Accounts: Create/Edit/Delete -----------------
@login_required
def account_create(request):
    if request.method == "POST":
        form = StoredAccountForm(request.POST, owner=request.user)   # ← owner پاس بده
        if form.is_valid():
            obj = form.save(commit=False)       # ← بدون save
            obj.owner = request.user            # ← اول owner را ست کن
            obj.save()                          # ← حالا ذخیره کن
            form.save(commit=True)              # ← این بار برای ست‌کردن تگ‌ها
            messages.success(request, "Account saved.")
            return redirect("account_list")
    else:
        form = StoredAccountForm(owner=request.user)                 # ← برای initial تگ‌ها
    return render(request, "accounts/form.html", {"form": form, "title": "Add Account"})

@login_required
def account_edit(request, pk):
    obj = get_object_or_404(StoredAccount, pk=pk, owner=request.user)
    if request.method == "POST":
        old_secret = obj.secret
        form = StoredAccountForm(request.POST, instance=obj, owner=request.user)
        if form.is_valid():
            updated = form.save(commit=False)
            if not form.cleaned_data.get("secret"):
                updated.secret = old_secret
            updated.save()
            form.save(commit=True)  # ← تگ‌ها را اینجا sync کن
            messages.success(request, "Account updated.")
            return redirect("account_list")
    else:
        form = StoredAccountForm(instance=obj, owner=request.user)
    return render(request, "accounts/form.html", {"form": form, "title": "Edit Account"})


@login_required
def account_delete(request, pk):
    obj = get_object_or_404(StoredAccount, pk=pk, owner=request.user)
    if request.method == "POST":
        obj.delete()
        messages.success(request, "Account deleted.")
        return redirect("account_list")
    return render(request, "accounts/confirm_delete.html", {"obj": obj})

# ----------------- Accounts: View with confirm (HTML flow) -----------------
@login_required
@ratelimit(key='ip', rate='10/m', block=True)
@require_http_methods(["GET", "POST"])
def account_view(request, pk):
    """
    صفحهٔ مشاهدهٔ جزئیات با فرم «تأیید پسورد» (HTML).
    اگر POST با پسورد صحیح بود، در قالب revealed=True ست می‌شود.
    """
    obj = get_object_or_404(StoredAccount, pk=pk, owner=request.user)
    from .forms import ConfirmPasswordForm
    from .models import SecretViewLog

    if request.method == "POST":
        form = ConfirmPasswordForm(request.POST)
        if form.is_valid():
            pwd = form.cleaned_data["password"]
            if request.user.check_password(pwd):
                SecretViewLog.objects.create(user=request.user, account=obj, note="user re-auth confirmed")
                return render(request, "accounts/view.html", {"obj": obj, "revealed": True})
            else:
                messages.error(request, "Password is incorrect.")
    else:
        form = ConfirmPasswordForm()

    return render(request, "accounts/view.html", {"obj": obj, "revealed": False, "confirm_form": form})

# ----------------- Accounts: Reveal API (JSON for modal) -----------------
@login_required
@require_POST
@rate_limit(scope="reveal", limit=5, window=60, block=300, json=True)
def account_secret_api(request, pk):
    obj = get_object_or_404(StoredAccount, pk=pk, owner=request.user)
    try:
        payload = json.loads(request.body.decode() or "{}")
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid JSON"}, status=400)

    password = (payload.get("password") or "").strip()
    if not password:
        return JsonResponse({"ok": False, "error": "Password required"}, status=400)

    if not request.user.check_password(password):
        return JsonResponse({"ok": False, "error": "Password is incorrect"}, status=403)

    # --- ثبت لاگ با جزئیات بیشتر
    from .models import SecretViewLog
    ip = request.META.get("REMOTE_ADDR", "")
    ua = request.META.get("HTTP_USER_AGENT", "")
    SecretViewLog.objects.create(
        user=request.user,
        account=obj,
        note=f"modal reveal; ip={ip}; ua={ua[:160]}",
    )

    # برگرداندن رمز (EncryptedTextField خودش دیکریپت می‌دهد)
    return JsonResponse({"ok": True, "secret": obj.secret})

