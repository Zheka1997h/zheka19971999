from rest_framework import viewsets, generics, permissions
from .models import Course, Lesson
from .serializers import CourseSerializer, LessonSerializer
from users.permissions import IsModerator, IsOwner


class CourseViewSet(viewsets.ModelViewSet):
    """Задание 2 + 3: права по action для ViewSet."""
    queryset = Course.objects.all()
    serializer_class = CourseSerializer

    def get_permissions(self):
        if self.action == 'create':
            # модератор НЕ может создавать
            return [permissions.IsAuthenticated(), ~IsModerator]
        elif self.action in ['update', 'partial_update']:
            # модератор ИЛИ владелец могут редактировать
            return [permissions.IsAuthenticated(), IsModerator | IsOwner]
        elif self.action == 'destroy':
            # модератор НЕ может удалять — только владелец своего
            return [permissions.IsAuthenticated(), IsOwner]
        # list / retrieve — все авторизованные
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        # Задание 3: привязка владельца при создании
        serializer.save(owner=self.request.user)


class LessonListCreateView(generics.ListCreateAPIView):
    """Задание 2 + 3: права по методу для Generics."""
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            # модератор НЕ может создавать уроки
            return [permissions.IsAuthenticated(), ~IsModerator]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        # Задание 3: привязка владельца при создании
        serializer.save(owner=self.request.user)


class LessonRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    """Задание 2 + 3: права по методу для Generics."""
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer

    def get_permissions(self):
        if self.request.method == 'DELETE':
            # модератор НЕ может удалять — только владелец
            return [permissions.IsAuthenticated(), IsOwner]
        # GET / PUT / PATCH — модератор ИЛИ владелец
        return [permissions.IsAuthenticated(), IsModerator | IsOwner]