# 32.1 импортируем get_object_or_404, APIView и Response для реализации управления подпиской
from django.shortcuts import get_object_or_404
# 33 импортируем timedelta и timezone для проверки интервала в 4 часа при обновлении курса или урока
from datetime import timedelta
from django.utils import timezone
# 32.2 импортируем декоратор swagger_auto_schema и типы openapi для ручного описания параметров и ответов API
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import viewsets, generics
from rest_framework.views import APIView
from rest_framework.response import Response
# 31 импортируем стандартный класс проверки авторизации
from rest_framework.permissions import IsAuthenticated
# 32.1 добавляем импорт модели Subscription для работы с подписками на курсы
from materials.models import Course, Lesson, Subscription
# 32.1 импортируем кастомный класс пагинации для вывода списков курсов и уроков
from materials.paginators import MaterialsPagination
from materials.serializers import CourseSerializer, LessonSerializer
# 31 импортируем классы разрешений для модераторов и владельцев объектов
from users.permissions import IsModer, IsOwner
# 33 импортируем асинхронную задачу Celery для отправки уведомлений об обновлении курса
from materials.tasks import send_course_update_email


class CourseViewSet(viewsets.ModelViewSet):
    # 30.1 указываем сериализатор для преобразования данных модели курса
    serializer_class = CourseSerializer
    # 30.1 определяем базовый набор объектов курсов из базы данных
    queryset = Course.objects.all()
    # 32.1 подключаем пагинатор для постраничного вывода списка курсов
    pagination_class = MaterialsPagination

    def perform_create(self, serializer):
        # 31 автоматически привязываем текущего пользователя в качестве владельца при создании курса
        serializer.save(owner=self.request.user)

    def perform_update(self, serializer):
        # 33 запоминаем время предыдущего обновления курса до сохранения новых данных
        previous_updated_at = serializer.instance.updated_at
        # 33 сохраняем обновленные данные курса
        course = serializer.save()

        # 33 запускаем фоновую задачу рассылки писем подписчикам, только если курс не обновлялся более 4 часов
        if not previous_updated_at or (timezone.now() - previous_updated_at > timedelta(hours=4)):
            send_course_update_email.delay(course.id)

    def get_queryset(self):
        # 31 возвращаем все курсы модераторам и только собственные курсы обычным пользователям
        if self.request.user.groups.filter(name='moders').exists():
            return Course.objects.all().order_by('id')
        return Course.objects.filter(owner=self.request.user).order_by('id')

    def get_permissions(self):
        # 31 запрещаем модераторам создание курсов через логическое отрицание ~IsModer
        if self.action == 'create':
            self.permission_classes = [IsAuthenticated, ~IsModer]
        # 31 разрешаем удаление курса только его владельцу (и не модератору)
        elif self.action == 'destroy':
            self.permission_classes = [IsAuthenticated, ~IsModer, IsOwner]
        # 31 разрешаем просмотр и редактирование курса модераторам или его владельцу
        elif self.action in ('retrieve', 'update', 'partial_update'):
            self.permission_classes = [IsAuthenticated, IsModer | IsOwner]
        # 31 разрешаем получение списка курсов всем авторизованным (фильтрация происходит в get_queryset)
        elif self.action == 'list':
            self.permission_classes = [IsAuthenticated]
        return [permission() for permission in self.permission_classes]


class LessonCreateAPIView(generics.CreateAPIView):
    # 30.1 указываем сериализатор для валидации и создания нового урока
    serializer_class = LessonSerializer
    # 31 запрещаем модераторам создавать новые уроки
    permission_classes = [IsAuthenticated, ~IsModer]

    def perform_create(self, serializer):
        # 31 автоматически привязываем текущего пользователя в качестве владельца при создании урока
        serializer.save(owner=self.request.user)


class LessonListAPIView(generics.ListAPIView):
    # 30.1 указываем сериализатор для отображения списка уроков
    serializer_class = LessonSerializer
    # 30.1 определяем базовый набор объектов уроков
    queryset = Lesson.objects.all()
    # 31 разрешаем просмотр списка уроков авторизованным пользователям
    permission_classes = [IsAuthenticated]
    # 32.1 подключаем пагинатор для постраничного вывода списка уроков
    pagination_class = MaterialsPagination

    def get_queryset(self):
        # 31 возвращаем все уроки модераторам и только собственные уроки обычным пользователям
        if self.request.user.groups.filter(name='moders').exists():
            return Lesson.objects.all().order_by('id')
        return Lesson.objects.filter(owner=self.request.user).order_by('id')


class LessonRetrieveAPIView(generics.RetrieveAPIView):
    # 30.1 указываем сериализатор для детального просмотра одного урока
    serializer_class = LessonSerializer
    # 30.1 определяем набор объектов уроков для поиска по идентификатору
    queryset = Lesson.objects.all()
    # 31 разрешаем просмотр одного урока модератору или его владельцу
    permission_classes = [IsAuthenticated, IsModer | IsOwner]


class LessonUpdateAPIView(generics.UpdateAPIView):
    # 30.1 указываем сериализатор для полного или частичного обновления урока
    serializer_class = LessonSerializer
    # 30.1 определяем набор объектов уроков для поиска редактируемой записи
    queryset = Lesson.objects.all()
    # 31 разрешаем редактирование урока модератору или его владельцу
    permission_classes = [IsAuthenticated, IsModer | IsOwner]

    def perform_update(self, serializer):
        # 33 сохраняем обновленный урок
        lesson = serializer.save()
        if lesson.course:
            # 33 запоминаем время предыдущего обновления связанного курса и обновляем его отметку времени
            previous_updated_at = lesson.course.updated_at
            lesson.course.save()

            # 33 уведомляем подписчиков курса, только если курс не обновлялся более 4 часов
            if not previous_updated_at or (timezone.now() - previous_updated_at > timedelta(hours=4)):
                send_course_update_email.delay(lesson.course.id)


class LessonDestroyAPIView(generics.DestroyAPIView):
    # 30.1 определяем набор объектов уроков для поиска и удаления записи
    queryset = Lesson.objects.all()
    # 31 разрешаем удаление урока только его владельцу (и не модератору)
    permission_classes = [IsAuthenticated, ~IsModer, IsOwner]


# 32.1 контроллер для установки или удаления подписки текущего пользователя на обновления курса
class SubscriptionAPIView(APIView):
    # 32.1 ограничиваем доступ к управлению подпиской только для авторизованных пользователей
    permission_classes = [IsAuthenticated]

    # 32.2 вручную описываем тело запроса, возможные ответы и ошибки для документации Swagger
    @swagger_auto_schema(
        operation_summary='Управление подпиской на курс',
        operation_description='Добавляет подписку текущего пользователя на курс, если её нет, или удаляет существующую.',
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            required=['course_id'],
            properties={
                'course_id': openapi.Schema(
                    type=openapi.TYPE_INTEGER,
                    description='ID курса, на который оформляется или отменяется подписка'
                )
            }
        ),
        responses={
            200: openapi.Response(
                description='Успешное изменение статуса подписки',
                examples={
                    'application/json': {'message': 'подписка добавлена'}
                }
            ),
            401: 'Пользователь не авторизован',
            404: 'Курс с указанным course_id не найден',
        }
    )
    def post(self, request, *args, **kwargs):
        # 32.1 получаем текущего авторизованного пользователя из запроса
        user = request.user
        # 32.1 извлекаем идентификатор курса из тела POST-запроса
        course_id = request.data.get('course_id')
        # 32.1 получаем объект курса из базы данных или возвращаем ошибку 404, если курс не найден
        course_item = get_object_or_404(Course, id=course_id)

        # 32.1 ищем существующую подписку текущего пользователя на выбранный курс
        subs_item = Subscription.objects.filter(user=user, course=course_item)

        if subs_item.exists():
            # 32.1 если подписка уже существует — удаляем её и формируем соответствующее сообщение
            subs_item.delete()
            message = 'подписка удалена'
        else:
            # 32.1 если подписки нет — создаем новую запись и формируем сообщение о добавлении
            Subscription.objects.create(user=user, course=course_item)
            message = 'подписка добавлена'

        # 32.1 возвращаем ответ API с результатом операции
        return Response({'message': message})
