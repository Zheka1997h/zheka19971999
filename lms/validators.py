from urllib.parse import urlparse
from rest_framework.exceptions import ValidationError


def validate_youtube_link(value):
    """
    Валидатор ссылки на видео.
    Разрешены только ссылки на youtube.com.
    """
    if not value:
        return value

    parsed = urlparse(value)
    host = parsed.netloc.lower()

    allowed_hosts = {'youtube.com', 'www.youtube.com'}

    if host not in allowed_hosts:
        raise ValidationError(
            'Ссылка на видео должна вести на youtube.com. '
            'Сторонние ресурсы запрещены.'
        )
    return value

######python manage.py test lms