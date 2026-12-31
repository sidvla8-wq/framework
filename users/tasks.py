from celery import shared_task
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta

User = get_user_model()


@shared_task
def block_inactive_users():
    old = timezone.now() - timedelta(days=30)
    User.objects.filter(
        is_active=True,
        last_login__isnull=False,
        last_login__lt=old
    ).update(is_active=False)
