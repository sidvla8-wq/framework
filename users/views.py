from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, status, viewsets
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import RegisterSerializer
from drf_spectacular.utils import extend_schema
from rest_framework.permissions import IsAuthenticated


from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from courses.services.stripe_service import get_payment_link, retrieve_stripe_session

from .models import Payment
from .permissions import IsOwnerOrReadOnly
from .serializers import (
    PaymentSerializer,
    UserProfileSerializer,
    UserRegisterSerializer,
)

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)

        user = serializer.instance
        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "refresh": str(refresh),
                "access": str(refresh.access_token),
                "user": UserProfileSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
            headers=headers,
        )


class UserProfileView(generics.RetrieveUpdateAPIView):
    queryset = User.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]

    def get_object(self):
        pk = self.kwargs.get("pk")
        if pk == "me" or pk is None:
            return self.request.user
        return super().get_object()


class UserProfileViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]


@extend_schema(summary='Создание платежа и получение ссылки на оплату', responses=PaymentSerializer)
class PaymentCreateAPIView(generics.CreateAPIView):
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        payment = serializer.save(user=self.request.user)
        payment.session_id, payment.link = get_payment_link(payment)
        payment.save()


class PaymentStatusAPIView(APIView):
    """Доп. задание: проверка статуса платежа по id сессии."""
    permission_classes = [IsAuthenticated]

    @extend_schema(responses={200: {'type': 'object', 'properties': {'status': {'type': 'string'}}}})
    def get(self, request, session_id):
        payment = get_object_or_404(Payment, session_id=session_id, user=request.user)
        payment.status = retrieve_stripe_session(session_id)
        payment.save()
        return Response({'status': payment.status})


class RegisterAPIView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
