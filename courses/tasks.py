from django.core.mail import send_mail
from django.conf import settings
from celery import shared_task


@shared_task
def send_update_notification(course_title, subscribers_emails):
    """Рассылаем письма об обновлении курса
    всем подписчикам, у кого есть подписка
    на курс."""

    for mail in subscribers_emails:
        send_mail(
            subject=f'В курсе {course_title} есть новые интересности.',
            message=f'Изучаешь курс {course_title}? Гоу смотреть новое! Я обновил.)))',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[mail],
            fail_silently=False

        )

    return f'Письма отправлены {len(subscribers_emails)} пользователям.'

