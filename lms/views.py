from rest_framework import viewsets, generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404

from .models import Course, Lesson, Subscription
from .serializers import CourseSerializer, LessonSerializer
from .paginators import CustomPagination
from users.permissions import IsModerator, IsOwner


class CourseViewSet(viewsets.ModelViewSet):
    """Курсы: права по action + пагинация."""
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    pagination_class = CustomPagination  # Задание 3

    def get_permissions(self):
        if self.action == 'create':
            return [permissions.IsAuthenticated, ~IsModerator]
        elif self.action in ['update', 'partial_update']:
            return [permissions.IsAuthenticated, IsModerator | IsOwner]
        elif self.action == 'destroy':
            return [permissions.IsAuthenticated, IsOwner]
        return [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class LessonListCreateView(generics.ListCreateAPIView):
    """Список + создание уроков. Пагинация."""
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    pagination_class = CustomPagination  # Задание 3

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated, ~IsModerator]
        return [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class LessonRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    """Детали/изменение/удаление урока."""
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer

    def get_permissions(self):
        if self.request.method == 'DELETE':
            return [permissions.IsAuthenticated, IsOwner]
        return [permissions.IsAuthenticated, IsModerator | IsOwner]


class SubscriptionView(APIView):
    """Задание 2: переключатель подписки (создать/удалить)."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        user = request.user
        course_id = request.data.get('course_id')

        if not course_id:
            return Response(
                {'error': 'Не передан course_id'},
                status=status.HTTP_400_BAD_REQUEST
            )

        course_item = get_object_or_404(Course, pk=course_id)
        subs_item = Subscription.objects.filter(user=user, course=course_item)

        if subs_item.exists():
            subs_item.delete()
            message = 'Подписка удалена'
        else:
            Subscription.objects.create(user=user, course=course_item)
            message = 'Подписка добавлена'

        return Response({"message": message})