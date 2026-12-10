# 33 импортируем экземпляр приложения Celery, чтобы он загружался при старте Django
from .celery import app as celery_app

__all__ = ('celery_app',)
