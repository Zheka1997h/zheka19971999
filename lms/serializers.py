from rest_framework import serializers
from .models import Course, Lesson, Subscription
from .validators import validate_youtube_link


class LessonSerializer(serializers.ModelSerializer):
    """Сериализатор урока. Ссылка на видео валидируется (только youtube.com)."""
    video_link = serializers.URLField(
        required=False,
        allow_blank=True,
        validators=[validate_youtube_link]
    )

    class Meta:
        model = Lesson
        fields = '__all__'
        extra_kwargs = {'owner': {'read_only': True}}


class CourseSerializer(serializers.ModelSerializer):
    """
    Сериализатор курса.
    - lessons_count: количество уроков
    - lessons: вложенные уроки
    - is_subscribed: подписан ли текущий пользователь
    """
    lessons_count = serializers.SerializerMethodField()
    lessons = LessonSerializer(many=True, read_only=True)
    is_subscribed = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = '__all__'
        extra_kwargs = {'owner': {'read_only': True}}

    def get_lessons_count(self, obj):
        return obj.lessons.count()

    def get_is_subscribed(self, obj):
        request = self.context.get('request')
        if not request or not request.user or not request.user.is_authenticated:
            return False
        return Subscription.objects.filter(user=request.user, course=obj).exists()