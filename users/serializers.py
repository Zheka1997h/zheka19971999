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


class PaymentCreateSerializer(serializers.Serializer):
    """Сериализатор для создания платежа через Stripe."""
    course_id = serializers.IntegerField(required=False, allow_null=True)
    lesson_id = serializers.IntegerField(required=False, allow_null=True)
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=1)

    def validate(self, data):
        if not data.get('course_id') and not data.get('lesson_id'):
            raise serializers.ValidationError('Необходимо указать course_id или lesson_id')
        if data.get('course_id') and data.get('lesson_id'):
            raise serializers.ValidationError('Можно указать только course_id или lesson_id')
        return data


class CustomUserSerializer(serializers.ModelSerializer):
    payment_history = serializers.SerializerMethodField()

    class Meta:
        model = CustomUser
        fields = ('id', 'email', 'first_name', 'last_name', 'phone', 'city', 'avatar', 'password', 'payment_history')
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        return CustomUser.objects.create_user(**validated_data)

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance

    def get_payment_history(self, obj):
        return PaymentSerializer(obj.payments.all(), many=True).data


class PublicUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ('id', 'email', 'first_name', 'phone', 'city', 'avatar')


############python manage.py test lms