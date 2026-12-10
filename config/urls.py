from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
# 32.2 импортируем права доступа и генератор схемы документации из drf_yasg
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

# 32.2 настраиваем метаданные и конфигурацию схемы OpenAPI (Swagger / ReDoc)
schema_view = get_schema_view(
    openapi.Info(
        title="LMS Platform API",
        default_version='v1',
        description="Документация REST API платформы онлайн-обучения",
        terms_of_service="https://google.com",
        contact=openapi.Contact(email="admin@mail.ru"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=[permissions.AllowAny,],
)

urlpatterns = [
    path('admin/', admin.site.urls),
    # 30.1 подключаем маршруты приложения materials
    path('', include('materials.urls', namespace='materials')),
    # 30.1 подключаем маршруты приложения users
    path('', include('users.urls', namespace='users')),

    # 32.2 подключаем маршруты интерактивной документации Swagger UI и ReDoc
    path('swagger<format>/', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
]

# 30.1 добавляем маршруты для раздачи загруженных медиафайлов в режиме отладки
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
