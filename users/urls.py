from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import UserViewSet, PaymentViewSet, PaymentCreateView, PaymentStatusView

router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'payments', PaymentViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('auth/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('payments/create/', PaymentCreateView.as_view(), name='payment-create'),
    path('payments/<int:payment_id>/status/', PaymentStatusView.as_view(), name='payment-status'),
]
############python manage.py test lms