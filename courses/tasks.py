from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone
from courses.models import Course, Subscription

from datetime import timedelta
from django.contrib.auth import get_user_model


@shared_task
def send_course_update_notification(course_id):
    course = Course.objects.get(pk=course_id)
    subs = Subscription.objects.filter(course=course)
    for sub in subs:
        send_mail(
            'Курс обновлён',
            f'В курсе «{course.name}» появились новые материалы.',
            'noreply@example.test',
            [sub.user.email],
            fail_silently=True,
        )


User = get_user_model()


@shared_task
def block_inactive_users():
    old = timezone.now() - timedelta(days=30)
    users = User.objects.filter(is_active=True, last_login__isnull=False, last_login__lt=old)
    users.update(is_active=False)
