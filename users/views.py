from rest_framework import viewsets, generics, permissions, status
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .serializers import CustomUserSerializer, PublicUserSerializer, PaymentSerializer
from .models import Payment
from .filters import PaymentFilter
from .permissions import IsModerator, IsOwner, IsSelf

CustomUser = get_user_model()


class RegisterView(generics.CreateAPIView):
    """Задание 1: регистрация — открыт для неавторизованных."""
    queryset = CustomUser.objects.all()
    serializer_class = CustomUserSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        email = request.data.get('email')
        if email and CustomUser.objects.filter(email=email).exists():
            return Response(
                {'email': ['Пользователь с таким email уже существует.']},
                status=status.HTTP_400_BAD_REQUEST
            )
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)


class UserViewSet(viewsets.ModelViewSet):
    """Задание 1 + Бонус: CRUD пользователей, закрыто авторизацией."""
    queryset = CustomUser.objects.all()

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy']:
            # редактировать/удалять только свой профиль
            return [permissions.IsAuthenticated(), IsSelf()]
        return [permissions.IsAuthenticated()]

    def get_serializer_class(self):
        # Бонус: чужой профиль — только общая информация
        if self.action == 'retrieve':
            pk = self.kwargs.get('pk')
            if pk and str(self.request.user.pk) != str(pk):
                return PublicUserSerializer
        return CustomUserSerializer


class PaymentViewSet(viewsets.ModelViewSet):
    """CRUD платежей с фильтрацией (закрыто авторизацией по умолчанию)."""
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    filterset_class = PaymentFilter
    ordering_fields = ['payment_date', 'amount']
    ordering = ['-payment_date']