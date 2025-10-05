# accounts/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser
from fernet_fields import EncryptedTextField
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.db import models


def user_avatar_path(instance, filename):
    return f"avatars/user_{instance.id}/{filename}"

class User(AbstractUser):
    # فیلدهای اضافه پروفایل
    company_name = models.CharField(max_length=150, blank=True)
    department = models.CharField(max_length=150, blank=True)
    job_title = models.CharField(max_length=150, blank=True)
    phone_mobile = models.CharField(max_length=50, blank=True)
    phone_internal = models.CharField(max_length=50, blank=True)
    avatar = models.ImageField(upload_to=user_avatar_path, blank=True, null=True)

    # ایمیل را یکتا کنیم (اختیاری)
    email = models.EmailField(_("email address"), unique=True, blank=True, null=True)

    def __str__(self):
        return self.username or self.email or f"User {self.pk}"


class AccountCategory(models.TextChoices):
    TELEGRAM = "telegram", "Telegram"
    WHATSAPP = "whatsapp", "WhatsApp"
    EMAIL = "email", "Email"
    DB = "db", "Database Account"
    SERVER = "server", "Server Account"
    BANK = "bank", "Bank Account"
    SOFTWARE = "software", "Software Account"
    WEBSITE = "website", "Website Account"
    OTHER = "other", "Other"


# --- NEW: Tag model ---
class Tag(models.Model):
    name  = models.CharField(max_length=50)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tags")

    class Meta:
        unique_together = ("owner", "name")
        ordering = ["name"]

    def __str__(self):
        return self.name



class StoredAccount(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="stored_accounts")

    category = models.CharField(
        max_length=20,
        choices=AccountCategory.choices,
        default=AccountCategory.OTHER
    )

    label = models.CharField(max_length=150, help_text="A short title to recognize this account (e.g., 'Company Gmail').")
    username = models.CharField(max_length=255, blank=True)
    address = models.CharField(max_length=255, blank=True, help_text="Host / URL / Address")
    # فیلد حساس رمزنگاری‌شده
    secret = EncryptedTextField(blank=True)  # password / token / api key

    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # در class StoredAccount:
    tags = models.ManyToManyField(Tag, blank=True, related_name="stored_accounts")

    class Meta:
        ordering = ["-updated_at"]
        indexes = [
            models.Index(fields=["owner", "category"]),
            models.Index(fields=["label"]),
        ]

    def __str__(self):
        return f"{self.label} ({self.category})"

class SecretViewLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    account = models.ForeignKey(StoredAccount, on_delete=models.CASCADE)
    viewed_at = models.DateTimeField(auto_now_add=True)
    note = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-viewed_at"]


