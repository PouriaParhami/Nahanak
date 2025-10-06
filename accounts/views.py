from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.views.decorators.http import require_http_methods, require_POST
from django.http import JsonResponse, HttpResponse, HttpResponseBadRequest
from django.utils import timezone

from django.contrib.auth.views import LoginView
from django.utils.decorators import method_decorator

import json, csv
from io import BytesIO

from .forms import RegisterForm, ProfileForm, StoredAccountForm
from .models import StoredAccount, AccountCategory, SecretViewLog

# ========== PDF / Excel ========== #
import openpyxl
from openpyxl.utils import get_column_letter

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

# ---------- Rate limiting ---------- #
from django_ratelimit.decorators import ratelimit
from core.ratelimit import rate_limit


# ========================= Static pages ========================= #
def home(request):
    return render(request, "home.html")

def about(request):
    return render(request, "about.html")


# ========================= Auth: Register ========================= #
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


# ========================= Auth: Login ========================= #
@method_decorator(ratelimit(key='ip', rate='5/m', method='POST', block=True), name='dispatch')
class SafeLoginView(LoginView):
    template_name = "auth/login.html"


# ========================= Profile ========================= #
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


# ========================= Helper for filters ========================= #
def _filtered_accounts_qs(request):
    q   = (request.GET.get("q") or "").strip()
    cat = (request.GET.get("category") or "").strip()
    tags_csv = (request.GET.get("tags") or "").strip()
    selected_tags = [t.strip() for t in tags_csv.split(",") if t.strip()]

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
        qs = qs.filter(tags__name__in=selected_tags).distinct()
    return qs.order_by("-updated_at")


# ========================= Verify Password for Secrets ========================= #
def _verify_include_secrets(request):
    """
    اگر کاربر درخواست POST داده باشد و include_secrets=1 باشد،
    وجود و درستی رمز حساب را بررسی می‌کند.
    """
    if request.method != "POST":
        return False, None
    include_secrets = request.POST.get("include_secrets") == "1"
    if not include_secrets:
        return False, None
    pw = (request.POST.get("password") or "").strip()
    if not pw:
        return False, "Password required."
    if not request.user.check_password(pw):
        return False, "Password is incorrect."
    return True, None


# ========================= Exports ========================= #
@login_required
@require_http_methods(["GET", "POST"])
def account_export_csv(request):
    qs = _filtered_accounts_qs(request)
    include_secrets, err = _verify_include_secrets(request)
    if err:
        return HttpResponseBadRequest(err)

    # Log each if secrets included
    if include_secrets:
        ip = request.META.get("REMOTE_ADDR", "")
        ua = (request.META.get("HTTP_USER_AGENT", "") or "")[:300]
        for a in qs:
            SecretViewLog.objects.create(user=request.user, account=a,
                note=f"csv_export_with_secrets; ip={ip}; ua={ua}")

    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="accounts.csv"'
    response.write('\ufeff')

    writer = csv.writer(response)
    writer.writerow(['Label','Category','Tags','Username','Address','Updated (local)'] +
                    (['Secret'] if include_secrets else []))

    tz = timezone.get_current_timezone()
    for a in qs:
        tags = ','.join(t.name for t in a.tags.all())
        updated = timezone.localtime(a.updated_at, tz).strftime("%Y-%m-%d %H:%M")
        row = [a.label, a.get_category_display(), tags, a.username, a.address, updated]
        if include_secrets:
            row.append(a.secret or "")
        writer.writerow(row)
    return response


@login_required
@require_http_methods(["GET", "POST"])
def account_export_excel(request):
    qs = _filtered_accounts_qs(request)
    include_secrets, err = _verify_include_secrets(request)
    if err:
        return HttpResponseBadRequest(err)

    if include_secrets:
        ip = request.META.get("REMOTE_ADDR", "")
        ua = (request.META.get("HTTP_USER_AGENT", "") or "")[:300]
        for a in qs:
            SecretViewLog.objects.create(user=request.user, account=a,
                note=f"excel_export_with_secrets; ip={ip}; ua={ua}")

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Accounts"

    headers = ['Label','Category','Tags','Username','Address','Updated (local)'] + (['Secret'] if include_secrets else [])
    ws.append(headers)

    tz = timezone.get_current_timezone()
    for a in qs:
        tags = ','.join(t.name for t in a.tags.all())
        updated = timezone.localtime(a.updated_at, tz).strftime("%Y-%m-%d %H:%M")
        row = [a.label, a.get_category_display(), tags, a.username, a.address, updated]
        if include_secrets:
            row.append(a.secret or "")
        ws.append(row)

    for col_idx, _ in enumerate(headers, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = 24

    out = BytesIO(); wb.save(out); out.seek(0)
    response = HttpResponse(out.read(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="accounts.xlsx"'
    return response


@login_required
@require_http_methods(["GET", "POST"])
def account_export_pdf(request):
    qs = _filtered_accounts_qs(request)
    include_secrets, err = _verify_include_secrets(request)
    if err:
        return HttpResponseBadRequest(err)

    if include_secrets:
        ip = request.META.get("REMOTE_ADDR", "")
        ua = (request.META.get("HTTP_USER_AGENT", "") or "")[:300]
        for a in qs:
            SecretViewLog.objects.create(user=request.user, account=a,
                note=f"pdf_export_with_secrets; ip={ip}; ua={ua}")

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4),
                            leftMargin=24, rightMargin=24,
                            topMargin=24, bottomMargin=24)

    styles = getSampleStyleSheet()
    elems = [Paragraph("Nahanak — Accounts Export", styles['Title']), Spacer(1, 8)]

    headers = ['Label','Category','Tags','Username','Address','Updated (local)'] + (['Secret'] if include_secrets else [])
    data = [headers]
    tz = timezone.get_current_timezone()

    for a in qs:
        tags = ', '.join(t.name for t in a.tags.all())
        updated = timezone.localtime(a.updated_at, tz).strftime("%Y-%m-%d %H:%M")
        row = [a.label, a.get_category_display(), tags, a.username, a.address or '', updated]
        if include_secrets:
            row.append(a.secret or "")
        data.append(row)

    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f1f3f5')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#212529')),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 10),
        ('ALIGN', (0,0), (-1,0), 'CENTER'),
        ('GRID', (0,0), (-1,-1), 0.25, colors.HexColor('#ced4da')),
        ('FONTSIZE', (0,1), (-1,-1), 9),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0,1), (-1,-1),
         [colors.whitesmoke, colors.HexColor('#fbfbfb')]),
    ]))
    elems.append(table)
    doc.build(elems)

    pdf = buffer.getvalue(); buffer.close()
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="accounts.pdf"'
    return response


# ========================= Account List ========================= #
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

    # دسته‌ها و تگ‌ها
    codes = StoredAccount.objects.filter(owner=request.user).values_list("category", flat=True).distinct()
    choice_map = dict(AccountCategory.choices)
    categories = [(code, choice_map.get(code, code)) for code in codes if code]

    from .models import Tag
    all_tags = list(Tag.objects.filter(owner=request.user).values_list("name", flat=True))

    return render(request, "accounts/list.html", {
        "accounts": qs.order_by("-updated_at"),
        "q": q,
        "category": cat,
        "categories": categories,
        "tags": all_tags,
        "selected_tags": ",".join(selected_tags),
    })


# ========================= Create / Edit / Delete ========================= #
@login_required
def account_create(request):
    if request.method == "POST":
        form = StoredAccountForm(request.POST, owner=request.user)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.owner = request.user
            obj.save()
            form.instance = obj
            form.save_m2m()
            messages.success(request, "Account saved.")
            return redirect("account_list")
    else:
        form = StoredAccountForm(owner=request.user)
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
            form.instance = updated
            form.save_m2m()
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


# ========================= View with confirm password ========================= #
@login_required
@ratelimit(key='ip', rate='10/m', block=True)
@require_http_methods(["GET", "POST"])
def account_view(request, pk):
    obj = get_object_or_404(StoredAccount, pk=pk, owner=request.user)
    from .forms import ConfirmPasswordForm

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


# ========================= Reveal Secret API (Modal) ========================= #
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

    ip = request.META.get("REMOTE_ADDR", "")
    ua = request.META.get("HTTP_USER_AGENT", "")
    SecretViewLog.objects.create(
        user=request.user,
        account=obj,
        note=f"modal reveal; ip={ip}; ua={ua[:160]}"
    )
    return JsonResponse({"ok": True, "secret": obj.secret})
