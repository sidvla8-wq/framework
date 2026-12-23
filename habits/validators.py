from django.core.exceptions import ValidationError

MAX_EXECUTION_TIME = 120  # секунды
MAX_PERIODICITY = 7       # дней


def validate_execution_time(value):
    if value > MAX_EXECUTION_TIME:
        raise ValidationError(
            f'Время выполнения не может превышать {MAX_EXECUTION_TIME} секунд.'
        )


def validate_no_reward_and_related(reward, related_habit):
    if reward and related_habit:
        raise ValidationError(
            'Нельзя одновременно указывать вознаграждение и связанную привычку.'
        )


def validate_related_habit_is_pleasant(related_habit):
    if related_habit and not related_habit.is_pleasant:
        raise ValidationError('Связанной может быть только приятная привычка.')


def validate_pleasant_habit_clean(is_pleasant, reward, related_habit):
    if is_pleasant and (reward or related_habit):
        raise ValidationError(
            'У приятной привычки не может быть вознаграждения или связанной привычки.'
        )


def validate_periodicity(value):
    if value < 1:
        raise ValidationError('Периодичность не может быть меньше одного дня.')
    if value > MAX_PERIODICITY:
        raise ValidationError(f'Нельзя выполнять привычку реже, чем раз в {MAX_PERIODICITY} дней.')
    