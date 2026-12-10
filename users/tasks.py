from datetime import timedelta
from celery import shared_task
from django.utils import timezone

from users.models import User


# 33 периодическая задача Celery для блокировки пользователей, не заходивших более месяца
@shared_task
def deactivate_inactive_users():
    # 33 вычисляем пороговую дату: 30 дней назад от текущего момента
    month_ago = timezone.now() - timedelta(days=30)

    # 33 находим активных пользователей (кроме суперпользователей), у которых last_login старше 30 дней
    inactive_users = User.objects.filter(
        is_active=True,
        is_superuser=False,
        last_login__lt=month_ago,
    )

    # 33 массово переводим найденных неактивных пользователей в статус is_active=False
    deactivated_count = inactive_users.update(is_active=False)
    return f'Заблокировано неактивных пользователей: {deactivated_count}'
