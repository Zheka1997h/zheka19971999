"""
Фоновые задачи Celery для LMS.
"""
from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mass_mail
from django.utils import timezone

from .models import Course, Subscription, CustomUser


@shared_task
def send_course_update_notification(course_id):
    """
    Задание 2: рассылка писем подписчикам об обновлении курса.
    Вызывается после успешного обновления курса.
    """
    try:
        course = Course.objects.get(pk=course_id)
    except Course.DoesNotExist:
        return {'error': f'Курс с id={course_id} не найден'}

    # Получаем всех подписчиков курса
    subscriptions = Subscription.objects.filter(course=course).select_related('user')

    if not subscriptions.exists():
        return {'message': 'Нет подписчиков, рассылка не отправлена'}

    # Формируем письма
    subject = f'Курс "{course.name}" обновлён'
    message = (
        f'Здравствуйте!\n\n'
        f'Курс "{course.name}", на который вы подписаны, был обновлён.\n'
        f'Зайдите в личный кабинет, чтобы посмотреть изменения.\n\n'
        f'С уважением, команда LMS'
    )

    email_list = []
    for sub in subscriptions:
        email_list.append((
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [sub.user.email],
        ))

    # Отправляем батчем (один SMTP-коннект на все письма)
    send_mass_mail(email_list, fail_silently=False)

    return {
        'message': f'Отправлено {len(email_list)} писем',
        'course': course.name,
    }


@shared_task
def send_course_update_notification_if_needed(course_id):
    """
    Дополнительное задание: проверка, что курс не обновлялся более 4 часов.
    Если обновлялся недавно — письмо не отправляем.
    """
    try:
        course = Course.objects.get(pk=course_id)
    except Course.DoesNotExist:
        return {'error': f'Курс с id={course_id} не найден'}

    # Проверка: курс обновлялся более 4 часов назад?
    four_hours_ago = timezone.now() - timedelta(hours=4)
    if course.updated_at >= four_hours_ago:
        return {
            'message': f'Курс "{course.name}" обновлялся менее 4 часов назад. '
                       f'Уведомление не отправлено.'
        }

    # Если прошло больше 4 часов — запускаем рассылку
    return send_course_update_notification(course_id)


@shared_task
def block_inactive_users():
    """
    Задание 3: блокировка пользователей, не заходивших более месяца.
    Периодическая задача (celery-beat).
    Выборка и обновление батчем — одним SQL-запросом.
    """
    one_month_ago = timezone.now() - timedelta(days=30)

    # Батчевое обновление: одним запросом блокируем всех неактивных
    updated_count = CustomUser.objects.filter(
        is_active=True,
        last_login__lt=one_month_ago,
    ).update(is_active=False)

    return {
        'message': f'Заблокировано пользователей: {updated_count}',
        'threshold': one_month_ago.isoformat(),
    }