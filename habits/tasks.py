from celery import shared_task
from django.utils import timezone

from .models import Habit
from .services import send_telegram_message


@shared_task
def send_habit_reminders():
    """Каждую минуту проверяет привычки, время которых наступило."""
    now = timezone.localtime(timezone.now())
    habits = Habit.objects.filter(user__telegram_chat_id__isnull=False)

    for habit in habits:
        if habit.time.hour != now.hour or habit.time.minute != now.minute:
            continue
        if habit.last_notification:
            days_passed = (now.date() - habit.last_notification.date()).days
            if days_passed < habit.periodicity:
                continue

        message = (
            f'Напоминание: пора выполнить привычку «{habit.action}» '
            f'в {habit.place}. У тебя есть {habit.execution_time} секунд!'
        )
        send_telegram_message(habit.user.telegram_chat_id, message)
        habit.last_notification = now
        habit.save(update_fields=['last_notification'])
