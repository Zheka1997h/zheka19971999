from rest_framework import viewsets, generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404

from .models import Course, Lesson, Subscription
from .serializers import CourseSerializer, LessonSerializer
from .paginators import CustomPagination
from users.permissions import IsModerator, IsOwner


class CourseViewSet(viewsets.ModelViewSet):
    """
    CRUD курсов.
    list — список всех курсов (пагинация)
    retrieve — детали курса + признак подписки
    create — создание курса (модератор не может)
    update — редактирование (модератор или владелец)
    destroy — удаление (только владелец)
    """
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    pagination_class = CustomPagination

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
    """
    Список и создание уроков.
    GET — список уроков (пагинация)
    POST — создание урока (модератор не может)
    """
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    pagination_class = CustomPagination

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated, ~IsModerator]
        return [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class LessonRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    """
    Детали, редактирование и удаление урока.
    GET — детали урока
    PUT/PATCH — редактирование (модератор или владелец)
    DELETE — удаление (только владелец)
    """
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer

    def get_permissions(self):
        if self.request.method == 'DELETE':
            return [permissions.IsAuthenticated, IsOwner]
        return [permissions.IsAuthenticated, IsModerator | IsOwner]


class SubscriptionView(APIView):
    """
    Переключатель подписки на курс.
    POST — если подписка есть, удаляет; если нет — создаёт.
    """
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