# nahanak/urls.py
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from accounts import views as acc_views
from django.contrib.auth import views as auth_views
from accounts.views import SafeLoginView
from accounts.views_auth import RateLimitedLoginView

urlpatterns = [
    path("admin/", admin.site.urls),

    path("", acc_views.home, name="home"),
    path("about/", acc_views.about, name="about"),

    path("login/", SafeLoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(next_page="home"), name="logout"),
    path("register/", acc_views.register, name="register"),

    path("profile/", acc_views.profile, name="profile"),

    path("accounts/", acc_views.account_list, name="account_list"),
    path("accounts/create/", acc_views.account_create, name="account_create"),
    path("accounts/<int:pk>/edit/", acc_views.account_edit, name="account_edit"),
    path("accounts/<int:pk>/delete/", acc_views.account_delete, name="account_delete"),
    # path("accounts/<int:pk>/view/", acc_views.account_view, name="account_view"),
    path("accounts/<int:pk>/secret/", acc_views.account_secret_api, name="account_secret_api"),

    # --- Exports (server-side) ---
    path("accounts/export/csv/",   acc_views.account_export_csv,   name="account_export_csv"),
    path("accounts/export/excel/", acc_views.account_export_excel, name="account_export_excel"),
    path("accounts/export/pdf/",   acc_views.account_export_pdf,   name="account_export_pdf"),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
