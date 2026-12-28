"""
Celery-инстанс для проекта.
Настраивается один раз и импортируется в __init__.py
"""
import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('config')

# Читаем настройки Celery из Django settings (префикс CELERY_)
app.config_from_object('django.conf:settings', namespace='CELERY')

# Автоматически находим tasks.py во всех приложениях
app.autodiscover_tasks()


@app.task(bind=True, ignore_result=True)
def debug_task(self):
    """Тестовая задача — проверяет, что Celery работает."""
    print(f'Request: {self.request!r}')