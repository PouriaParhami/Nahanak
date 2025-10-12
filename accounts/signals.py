from django.db.models.signals import post_save, pre_save, post_delete
from django.dispatch import receiver
from django.forms.models import model_to_dict
from .models import StoredAccount, AccountAuditLog

@receiver(pre_save, sender=StoredAccount)
def _capture_before_update(sender, instance, **kwargs):
    if not instance.pk:
        instance.__before_state = None
    else:
        try:
            prev = sender.objects.get(pk=instance.pk)
            instance.__before_state = prev
        except sender.DoesNotExist:
            instance.__before_state = None

@receiver(post_save, sender=StoredAccount)
def _log_create_update(sender, instance, created, **kwargs):
    before = getattr(instance, "__before_state", None)
    secret_changed = False
    changed = []
    if created:
        act = 'created'
    else:
        act = 'updated'
        if before:
            # فهرست فیلدهایی که تغییر کرده‌اند
            fields = ['label','username','address','description','category','secret']
            for f in fields:
                old = getattr(before, f, None)
                new = getattr(instance, f, None)
                if old != new:
                    if f == 'secret':
                        secret_changed = True
                    changed.append(f)

    AccountAuditLog.objects.create(
        actor=getattr(instance, "_actor", None),  # در ویو set می‌کنیم
        account=instance,
        owner=instance.owner,
        action=act,
        secret_changed=secret_changed,
        changed_fields=changed or None
    )

@receiver(post_delete, sender=StoredAccount)
def _log_delete(sender, instance, **kwargs):
    AccountAuditLog.objects.create(
        actor=getattr(instance, "_actor", None),
        account=None,
        owner=instance.owner,
        action='deleted',
        secret_changed=False,
        changed_fields=None
    )
