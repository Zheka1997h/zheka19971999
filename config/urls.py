"""
Django settings for config project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect  # ← ДОБАВИТЬ ЭТУ СТРОКУ

# Функция для редиректа с корня на админку
def redirect_to_admin(request):
    return redirect('/admin/')

urlpatterns = [
    path('', redirect_to_admin),  # ← ДОБАВИТЬ ЭТУ СТРОКУ (редирект с корня)
    path('admin/', admin.site.urls),
    path('api/', include('users.urls')),
    path('api/', include('lms.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

#####################