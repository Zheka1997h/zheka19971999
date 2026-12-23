from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Payment

CustomUser = get_user_model()


class PaymentSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source='user.email', read_only=True)
    course_name = serializers.CharField(source='course.name', read_only=True, default=None)
    lesson_name = serializers.CharField(source='lesson.name', read_only=True, default=None)

    class Meta:
        model = Payment
        fields = '__all__'


class CustomUserSerializer(serializers.ModelSerializer):
    """Полный профиль (для себя / админа)."""
    payment_history = serializers.SerializerMethodField()

    class Meta:
        model = CustomUser
        fields = ('id', 'email', 'first_name', 'last_name', 'phone', 'city', 'avatar', 'password', 'payment_history')
        extra_kwargs = {
            'password': {'write_only': True},
        }

    def create(self, validated_data):
        user = CustomUser.objects.create_user(**validated_data)
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance

    def get_payment_history(self, obj):
        payments = obj.payments.all()
        return PaymentSerializer(payments, many=True).data


class PublicUserSerializer(serializers.ModelSerializer):
    """Бонус: чужой профиль — без password, last_name, payment_history."""
    class Meta:
        model = CustomUser
        fields = ('id', 'email', 'first_name', 'phone', 'city', 'avatar')
        ####
####