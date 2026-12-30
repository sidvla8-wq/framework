from django.shortcuts import get_object_or_404
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


from .models import Course, Payment, Lesson
from .serializers import CourseSerializer, PaymentSerializer, LessonSerializer
from .services.stripe_service import (
    create_stripe_product,
    create_stripe_price,
    create_checkout_session,

)
from django.conf import settings


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [AllowAny]  # на время проверки куратором

    def create(self, request, *args, **kwargs):
        """Создание платежа: продукт + цена + сессия в Stripe, ссылка на оплату."""
        serializer = PaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        course = serializer.validated_data["course"]
        amount_cents = int(course.price * 100)  # цена в копейках

        # 1. Продукт в Stripe
        product = create_stripe_product(
            name=course.title,
            description=course.description or "Курс на платформе",
        )

        # 2. Цена в Stripe (копейки, привязка к product_id)
        price = create_stripe_price(
            product_id=product.id,
            unit_amount_cents=amount_cents,
            currency=settings.STRIPE_CURRENCY,
        )

        # 3. Сессия оплаты
        session = create_checkout_session(
            price_id=price.id,
            success_url="http://127.0.0.1:8000/payment/success",
            cancel_url="http://127.0.0.1:8000/payment/cancel",
        )

        # 4. Сохраняем платёж со всеми данными Stripe
        payment = Payment.objects.create(
            user=request.user if request.user.is_authenticated else None,
            course=course,
            amount=amount_cents,
            currency=settings.STRIPE_CURRENCY,
            stripe_product_id=product.id,
            stripe_price_id=price.id,
            stripe_session_id=session.id,
            checkout_url=session.url,
            status="pending",
        )

        output = PaymentSerializer(payment)
        return Response(output.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"], url_path="status")
    def payment_status(self, request, pk=None):
        """Проверка статуса платежа через Stripe Session Retrieve."""
        payment = get_object_or_404(Payment, pk=pk)

        if not payment.stripe_session_id:
            return Response(
                {"error": "У платежа нет сессии Stripe"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        session = retrieve_checkout_session(payment.stripe_session_id)

        if session.payment_status == "paid" and payment.status != "paid":
            payment.status = "paid"
            payment.save(update_fields=["status"])

        return Response({
            "payment_id": payment.id,
            "payment_status": session.payment_status,  # paid / unpaid
            "local_status": payment.status,
        })

def partial_update(self, request, *args, **kwargs):
    response = super().partial_update(request, *args, **kwargs)
    course = self.get_object()
    send_course_update_notification.delay(course.id)
    return response

class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [AllowAny]  # для тестов


class LessonViewSet(viewsets.ModelViewSet):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [AllowAny]