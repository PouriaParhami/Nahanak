from django.contrib import admin
from django.contrib.auth import get_user_model
from .models import StoredAccount, Tag, SecretViewLog, AccountAuditLog

# --- User admin (برای کارکرد autocomplete_fields روی FK/M2M به User) ---
User = get_user_model()

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    # autocomplete_fields نیاز دارد که این admin برای User search_fields داشته باشد
    search_fields = ("username", "email", "first_name", "last_name")
    list_display  = ("username", "email", "first_name", "last_name", "is_active", "is_staff", "is_superuser")
    list_filter   = ("is_staff", "is_superuser", "is_active")
    ordering      = ("username",)
    # اگر فیلدهای سفارشی دیگری در User دارید می‌توانید اینجا customize کنید

@admin.register(StoredAccount)
class StoredAccountAdmin(admin.ModelAdmin):
    list_display = ("label", "owner", "username", "category", "updated_at")
    search_fields = ("label", "username", "address", "description", "owner__username")
    list_filter = ("category", "updated_at")
    autocomplete_fields = ("owner", "tags")  # owner→User , tags→Tag (هر دو admin با search_fields دارند)

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name", "owner")
    search_fields = ("name", "owner__username")
    autocomplete_fields = ("owner",)  # owner→User (admin دارد)

@admin.register(SecretViewLog)
class SecretViewLogAdmin(admin.ModelAdmin):
    list_display = ("viewer", "target_user", "account", "action", "success", "created_at")
    search_fields = ("viewer__username", "target_user__username", "account__label", "note", "ip", "user_agent")
    list_filter = ("action", "success", "created_at")
    autocomplete_fields = ("viewer", "target_user", "account")  # viewer/target_user→User
    readonly_fields = ("created_at",)

@admin.register(AccountAuditLog)
class AccountAuditLogAdmin(admin.ModelAdmin):
    list_display = ("actor", "owner", "account", "action", "secret_changed", "created_at")
    search_fields = ("actor__username", "owner__username", "account__label")
    list_filter = ("action", "secret_changed", "created_at")
    autocomplete_fields = ("actor", "owner", "account")  # actor/owner→User
    readonly_fields = ("created_at",)
