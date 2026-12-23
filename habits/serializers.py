from rest_framework import serializers

from .models import Habit
from . import validators


class HabitSerializer(serializers.ModelSerializer):
    user = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        model = Habit
        fields = '__all__'
        read_only_fields = ('last_notification',)

    def validate(self, data):
        validators.validate_no_reward_and_related(
            data.get('reward'), data.get('related_habit')
        )
        validators.validate_related_habit_is_pleasant(data.get('related_habit'))
        validators.validate_pleasant_habit_clean(
            data.get('is_pleasant'), data.get('reward'), data.get('related_habit')
        )
        return data

    def validate_execution_time(self, value):
        validators.validate_execution_time(value)
        return value

    def validate_periodicity(self, value):
        validators.validate_periodicity(value)
        return value


class PublicHabitSerializer(serializers.ModelSerializer):
    """Для списка публичных привычек: без личных полей создателя."""

    class Meta:
        model = Habit
        fields = ('action', 'place', 'time', 'periodicity', 'execution_time')
        