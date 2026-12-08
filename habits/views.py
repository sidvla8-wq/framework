from rest_framework import viewsets, generics

from .models import Habit
from .paginations import HabitPagination
from .permissions import IsOwner
from .serializers import HabitSerializer, PublicHabitSerializer


class HabitViewSet(viewsets.ModelViewSet):
    """CRUD привычек: пользователь видит только свои."""
    serializer_class = HabitSerializer
    permission_classes = [IsOwner]
    pagination_class = HabitPagination

    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user).order_by('id')


class PublicHabitListAPIView(generics.ListAPIView):
    """Список публичных привычек — доступен без редактирования."""
    serializer_class = PublicHabitSerializer
    pagination_class = HabitPagination

    def get_queryset(self):
        return Habit.objects.filter(is_public=True).order_by('id')
