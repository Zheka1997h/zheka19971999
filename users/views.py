from rest_framework import viewsets, permissions
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .serializers import CustomUserSerializer, PublicUserSerializer, PaymentSerializer
from .models import Payment
from .filters import PaymentFilter
from .permissions import IsSelf

CustomUser = get_user_model()


class UserViewSet(viewsets.ModelViewSet):
    """
    Задание 1 + Бонус: CRUD пользователей.
    Регистрация (POST) открыта для всех, остальные действия — по авторизации.
    """
    queryset = CustomUser.objects.all()

    def get_permissions(self):
        # Замечание 4: везде КЛАССЫ без скобок (единый вид по документации DRF)
        if self.action == 'create':
            # Регистрация — открыта
            return [permissions.AllowAny]
        if self.action in ['update', 'partial_update', 'destroy']:
            # Изменять/удалять можно только свой профиль
            return [permissions.IsAuthenticated, IsSelf]
        # list / retrieve — только авторизованные
        return [permissions.IsAuthenticated]

    def get_serializer_class(self):
        # Бонус: чужой профиль отдаём в сокращённом виде
        if self.action == 'retrieve':
            pk = self.kwargs.get('pk')
            if pk and str(self.request.user.pk) != str(pk):
                return PublicUserSerializer
        return CustomUserSerializer

    def perform_create(self, serializer):
        # Замечание преподавателя: регистрация без отдельного RegisterView.
        # Пароль хэшируется внутри serializer.create() -> create_user().
        serializer.save()

    def create(self, request, *args, **kwargs):
        """Проверка дубликата email при регистрации."""
        email = request.data.get('email')
        if email and CustomUser.objects.filter(email=email).exists():
            return Response(
                {'email': ['Пользователь с таким email уже существует.']},
                status=400
            )
        return super().create(request, *args, **kwargs)


class PaymentViewSet(viewsets.ModelViewSet):
    """CRUD платежей с фильтрацией (закрыто авторизацией по умолчанию)."""
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    filterset_class = PaymentFilter
    ordering_fields = ['payment_date', 'amount']
    ordering = ['-payment_date']


    ####
####