import os
from pathlib import Path
from dotenv import load_dotenv
# 33 импортируем timedelta для настройки периодичности запуска задач celery-beat
from datetime import timedelta


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')

SECRET_KEY = os.getenv('SECRET_KEY')

DEBUG = os.getenv('DEBUG', 'False') == 'True'

# 32.2 загружаем секретный ключ Stripe из переменных окружения
STRIPE_API_KEY = os.getenv('STRIPE_API_KEY')

# 34.2 загружаем список разрешенных хостов из переменных окружения для работы в Docker
ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', '127.0.0.1,localhost,0.0.0.0').split(',')


INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # 30.1 подключаем библиотеку Django REST Framework согласно документации
    'rest_framework',
    # 30.2 подключаем библиотеку django-filter для фильтрации данных в API
    'django_filters',
    # 31 подключаем библиотеку для работы с JWT-аутентификацией
    'rest_framework_simplejwt',
    # 32.2 подключаем библиотеку drf-yasg для генерации документации Swagger и ReDoc
    'drf_yasg',
    # 33 подключаем планировщик периодических задач django-celery-beat
    'django_celery_beat',

    # 30.1 регистрируем созданные приложения проекта
    'users',
    'materials',
]


# 31 настраиваем глобальные параметры DRF: фильтрацию, JWT-аутентификацию и доступ по умолчанию
REST_FRAMEWORK = {
    'DEFAULT_FILTER_BACKENDS': (
        'django_filters.rest_framework.DjangoFilterBackend',
    ),
    # 31 устанавливаем JWT-аутентификацию в качестве основного способа проверки токенов
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    # 31 закрываем все эндпоинты проекта по умолчанию только для авторизованных пользователей
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
}


# 31 задаем время жизни access и refresh JWT-токенов
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
}


MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


ROOT_URLCONF = 'config.urls'


TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]


WSGI_APPLICATION = 'config.wsgi.application'

# 34.2 выносим параметры подключения к PostgreSQL в переменные окружения .env
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('POSTGRES_DB'),
        'USER': os.getenv('POSTGRES_USER'),
        'PASSWORD': os.getenv('POSTGRES_PASSWORD'),
        'HOST': os.getenv('POSTGRES_HOST'),
        'PORT': os.getenv('POSTGRES_PORT', '5432'), # внутри своей сети Docker Compose всегда слушает стандартный порт 5432
    }
}



# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.postgresql',
#         'NAME': '30-1_Django_DZ',
#         'USER': 'postgres',
#         'PASSWORD': '16011984',
#         'HOST': 'localhost',
#         'PORT': '5433',
#     }
# }


AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


STATIC_URL = 'static/'


MAILERS = {
    'default': {
        'BACKEND': 'django.core.mail.backends.console.EmailBackend',
    },
}

# 30.1 переопределяем стандартную модель пользователя Django на нашу кастомную модель из приложения users
AUTH_USER_MODEL = 'users.User'


# 30.1 указываем URL-префикс для обращения к загруженным медиафайлам
MEDIA_URL = '/media/'

# 30.1 определяем путь к папке на диске, куда будут сохраняться загруженные изображения
MEDIA_ROOT = BASE_DIR / 'media'


# 32.2 настраиваем схему JWT-авторизации (Bearer Token) в интерфейсе Swagger UI
SWAGGER_SETTINGS = {
    'SECURITY_DEFINITIONS': {
        'Bearer': {
            'type': 'apiKey',
            'name': 'Authorization',
            'in': 'header',
            'description': 'Введите JWT-токен в формате: Bearer <ваш_access_токен>'
        }
    }
}


# 33 загружаем настройки подключения к брокеру и бэкенду результатов Redis из переменных окружения
CELERY_BROKER_URL = os.getenv('CELERY_BROKER_URL', 'redis://127.0.0.1:6379/0')
CELERY_RESULT_BACKEND = os.getenv('CELERY_RESULT_BACKEND', 'redis://127.0.0.1:6379/0')

# 33 синхронизируем часовой пояс Celery с часовым поясом проекта Django
CELERY_TIMEZONE = TIME_ZONE

# 33 настраиваем хранение расписания периодических задач celery-beat в базе данных Django
CELERY_BEAT_SCHEDULER = 'django_celery_beat.schedulers:DatabaseScheduler'

# 33 расписание периодических задач для планировщика celery-beat (ежедневная проверка неактивных пользователей) Задание 3
CELERY_BEAT_SCHEDULE = {
    'deactivate-inactive-users-daily': {
        'task': 'users.tasks.deactivate_inactive_users',
        'schedule': timedelta(days=1),
    },
}


# 33 настраиваем параметры отправки электронной почты (SMTP или вывод в консоль при пустом логине)
EMAIL_HOST = os.getenv('EMAIL_HOST', 'smtp.yandex.ru')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', 465))
EMAIL_USE_SSL = os.getenv('EMAIL_USE_SSL', 'True') == 'True'
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD')
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER or 'noreply@lms-platform.ru'

if EMAIL_HOST_USER and EMAIL_HOST_PASSWORD:
    # 33 используем реальный SMTP-сервер, если указаны учетные данные в .env
    EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
else:
    # 33 выводим отправляемые письма в консоль воркера Celery для удобного локального тестирования
    EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
