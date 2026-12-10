from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from materials.models import Course, Subscription


# 33 асинхронная задача Celery для отправки писем подписчикам при обновлении курса или его уроков
@shared_task
def send_course_update_email(course_id):
    # 33 получаем объект обновленного курса из базы данных
    course = Course.objects.filter(id=course_id).first()
    if not course:
        return

    # 33 находим все подписки на данный курс и собираем список email-адресов подписчиков
    subscriptions = Subscription.objects.filter(course=course).select_related('user')
    recipient_list = [sub.user.email for sub in subscriptions if sub.user.email]

    # 33 если у курса есть подписчики — отправляем каждому письмо с уведомлением об обновлении
    if recipient_list:
        send_mail(
            subject=f'Обновление курса «{course.title}»',
            message=f'Здравствуйте! Материалы курса «{course.title}» были обновлены. Зайдите на платформу, чтобы ознакомиться с изменениями.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=recipient_list,
            fail_silently=False,
        )
