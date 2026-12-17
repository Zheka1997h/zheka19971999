from rest_framework import viewsets
from .models import CustomUser, Payment
from .serializers import CustomUserSerializer, PaymentSerializer
from .filters import PaymentFilter


class UserViewSet(viewsets.ModelViewSet):
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer


class PaymentViewSet(viewsets.ModelViewSet):
    """CRUD для платежей с фильтрацией"""
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    filterset_class = PaymentFilter
    ordering_fields = ['payment_date', 'amount']
    ordering = ['-payment_date']