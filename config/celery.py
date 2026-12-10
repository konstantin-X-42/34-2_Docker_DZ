import os
from celery import Celery

# 33 устанавливаем модуль настроек Django по умолчанию для программы 'celery'
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# 33 создаем экземпляр приложения Celery с именем проекта
app = Celery('config')

# 33 загружаем настройки Celery из файла settings.py с префиксом CELERY_
app.config_from_object('django.conf:settings', namespace='CELERY')

# 33 автоматически обнаруживаем и регистрируем задачи в файлах tasks.py всех приложений Django
app.autodiscover_tasks()
