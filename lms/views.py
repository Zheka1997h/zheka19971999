from rest_framework import viewsets, generics, permissions
from .models import Course, Lesson
from .serializers import CourseSerializer, LessonSerializer
from users.permissions import IsModerator, IsOwner


class CourseViewSet(viewsets.ModelViewSet):
    """Задание 2 + 3: права по action для ViewSet."""
    queryset = Course.objects.all()
    serializer_class = CourseSerializer

    def get_permissions(self):
        # ЕДИНЫЙ ВИД: классы без скобок, операторы | и ~ применяются к классам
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
    """Задание 2 + 3: права по методу для Generics."""
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated, ~IsModerator]
        return [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class LessonRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    """Задание 2 + 3: права по методу для Generics."""
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer

    def get_permissions(self):
        if self.request.method == 'DELETE':
            return [permissions.IsAuthenticated, IsOwner]
        return [permissions.IsAuthenticated, IsModerator | IsOwner]