# accounts/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, StoredAccount
from .models import SecretViewLog

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        ("Profile", {
            "fields": ("company_name", "department", "job_title", "phone_mobile", "phone_internal", "avatar")
        }),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        (None, {"fields": ("email",)}),
    )
    list_display = ("username", "email", "first_name", "last_name", "company_name", "department", "is_staff")
    search_fields = ("username", "email", "first_name", "last_name", "company_name", "department")

@admin.register(SecretViewLog)
class SecretViewLogAdmin(admin.ModelAdmin):
    list_display = ("user", "account", "viewed_at", "note")
    search_fields = ("user__username", "account__label", "note")
    list_filter = ("viewed_at",)

# جلوگیری از نمایش فیلد secret در فرم ادمین StoredAccount
@admin.register(StoredAccount)
class StoredAccountAdmin(admin.ModelAdmin):
    list_display = ("label", "owner", "category", "updated_at")
    search_fields = ("label", "username", "address", "description")
    list_filter = ("owner", "category", "tags")
    filter_horizontal = ("tags",)
    # exclude = ("secret",)  # مهم: فیلد رمز را از فرم ادمین حذف کن

from .models import StoredAccount, Tag

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name", "owner")
    search_fields = ("name",)
    list_filter = ("owner",)


