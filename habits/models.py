from django.conf import settings
from django.db import models


class Habit(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='habits',
        verbose_name='Создатель привычки'
    )
    place = models.CharField(max_length=100, verbose_name='Место')
    time = models.TimeField(verbose_name='Время выполнения')
    action = models.CharField(max_length=255, verbose_name='Действие')
    is_pleasant = models.BooleanField(default=False, verbose_name='Признак приятной привычки')
    related_habit = models.ForeignKey(
        'self', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='linked', verbose_name='Связанная привычка'
    )
    periodicity = models.PositiveSmallIntegerField(
        default=1, verbose_name='Периодичность выполнения (в днях)'
    )
    reward = models.CharField(max_length=255, blank=True, null=True, verbose_name='Вознаграждение')
    execution_time = models.PositiveSmallIntegerField(
        help_text='Время на выполнение в секундах (не более 120)',
        verbose_name='Время на выполнение'
    )
    is_public = models.BooleanField(default=False, verbose_name='Публичная привычка')
    last_notification = models.DateTimeField(null=True, blank=True, editable=False)

    class Meta:
        verbose_name = 'Привычка'
        verbose_name_plural = 'Привычки'

    def __str__(self):
        return self.action
    