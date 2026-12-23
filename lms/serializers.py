from rest_framework import serializers
from .models import Course, Lesson


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = '__all__'
        extra_kwargs = {
            'owner': {'read_only': True},  # заполняется в perform_create
        }


class CourseSerializer(serializers.ModelSerializer):
    # Задание 1 прошлой домашки: количество уроков
    lessons_count = serializers.SerializerMethodField()
    # Задание 3 прошлой домашки: вложенные уроки
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model = Course
        fields = '__all__'
        extra_kwargs = {
            'owner': {'read_only': True},  # заполняется в perform_create
        }

    def get_lessons_count(self, obj):
        return obj.lessons.count()


####