from rest_framework.permissions import BasePermission


class IsAdminRole(BasePermission):
    """仅管理员可访问（角色为 admin 或超级用户）。"""

    message = "Доступно только администратору"

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and getattr(user, "is_admin_role", False))
