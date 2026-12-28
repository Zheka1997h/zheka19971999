from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from django.conf import settings

from .serializers import (
    CustomUserSerializer, PublicUserSerializer,
    PaymentSerializer, PaymentCreateSerializer,
)
from .models import Payment
from .filters import PaymentFilter
from .permissions import IsSelf
from .services import create_payment_in_stripe, retrieve_checkout_session

CustomUser = get_user_model()


class UserViewSet(viewsets.ModelViewSet):
    """
    CRUD пользователей.
    create — регистрация (открыто)
    retrieve/list — авторизованные
    update/destroy — только свой профиль
    """
    queryset = CustomUser.objects.all()

    def get_permissions(self):
        if self.action == 'create':
            return [permissions.AllowAny]
        if self.action in ['update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated, IsSelf]
        return [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'retrieve':
            pk = self.kwargs.get('pk')
            if pk and str(self.request.user.pk) != str(pk):
                return PublicUserSerializer
        return CustomUserSerializer

    def perform_create(self, serializer):
        serializer.save()

    def create(self, request, *args, **kwargs):
        email = request.data.get('email')
        if email and CustomUser.objects.filter(email=email).exists():
            return Response(
                {'email': ['Пользователь с таким email уже существует.']},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().create(request, *args, **kwargs)


class PaymentViewSet(viewsets.ModelViewSet):
    """CRUD платежей с фильтрацией."""
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    filterset_class = PaymentFilter
    ordering_fields = ['payment_date', 'amount']
    ordering = ['-payment_date']


class PaymentCreateView(APIView):
    """
    Создание платежа через Stripe.
    Принимает course_id или lesson_id и сумму.
    Возвращает ссылку на оплату.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = PaymentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        course_id = data.get('course_id')
        lesson_id = data.get('lesson_id')
        amount = data['amount']

        if course_id:
            from lms.models import Course
            course = get_object_or_404(Course, pk=course_id)
            product_name = f"Курс: {course.name}"
        else:
            from lms.models import Lesson
            lesson = get_object_or_404(Lesson, pk=lesson_id)
            product_name = f"Урок: {lesson.name}"

        success_url = f"{settings.FRONTEND_URL}/payment/success?session_id={{CHECKOUT_SESSION_ID}}"
        cancel_url = f"{settings.FRONTEND_URL}/payment/cancel"

        try:
            stripe_data = create_payment_in_stripe(
                product_name=product_name,
                amount_rubles=amount,
                success_url=success_url,
                cancel_url=cancel_url,
                metadata={
                    'user_id': str(request.user.pk),
                    'course_id': str(course_id or ''),
                    'lesson_id': str(lesson_id or ''),
                },
            )

            payment = Payment.objects.create(
                user=request.user,
                course_id=course_id,
                lesson_id=lesson_id,
                amount=amount,
                payment_method='card',
                status='pending',
                stripe_product_id=stripe_data['stripe_product_id'],
                stripe_price_id=stripe_data['stripe_price_id'],
                stripe_session_id=stripe_data['stripe_session_id'],
                payment_link=stripe_data['payment_link'],
            )

            return Response({
                'message': 'Платёж создан. Перейдите по ссылке для оплаты.',
                'payment_id': payment.id,
                'payment_link': stripe_data['payment_link'],
                'stripe_session_id': stripe_data['stripe_session_id'],
                'amount': str(amount),
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response(
                {'error': f'Ошибка при создании платежа в Stripe: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class PaymentStatusView(APIView):
    """Проверка статуса платежа через Stripe."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, payment_id):
        payment = get_object_or_404(Payment, pk=payment_id, user=request.user)

        if not payment.stripe_session_id:
            return Response(
                {'error': 'Платёж не связан со Stripe'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            session_data = retrieve_checkout_session(payment.stripe_session_id)

            if session_data['status'] == 'paid':
                payment.status = 'paid'
                payment.save(update_fields=['status'])

            return Response({
                'payment_id': payment.id,
                'stripe_status': session_data['status'],
                'our_status': payment.status,
                'amount_total': session_data['amount_total'],
                'currency': session_data['currency'],
            })

        except Exception as e:
            return Response(
                {'error': f'Ошибка получения статуса: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


############python manage.py test lms