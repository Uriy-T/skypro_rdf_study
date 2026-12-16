from datetime import timedelta
from django.utils import timezone
from django.contrib.auth import get_user_model
from celery import shared_task

@shared_task
def deactivate_inactive_users():
    """Проверяем пользователей на момент последней активности.
    Если давность даты превышает установленный лимит (по умолчанию
    месяц), то пользователь автоматически деактивируется.
    """

    User = get_user_model()
    border_date = timezone.now() - timedelta(days=30)

    count = User.objects.filter(
        is_active=True,
        last_login__isnull=False,
        last_login__lt=border_date
    ).update(is_active=False)

    return f'Деактивировано пользователей: {count}'