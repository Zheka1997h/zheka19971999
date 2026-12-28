from rest_framework import permissions


class IsModerator(permissions.BasePermission):
    """Модератор — член группы 'Moderators'."""
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.groups.filter(name='Moderators').exists()


class IsOwner(permissions.BasePermission):
    """Доступ к объекту, только если пользователь — его владелец."""
    def has_object_permission(self, request, view, obj):
        return obj.owner == request.user


class IsSelf(permissions.BasePermission):
    """Доступ только к своему профилю."""
    def has_object_permission(self, request, view, obj):
        return obj == request.user


############python manage.py test lms