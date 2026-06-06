from rest_framework.permissions import BasePermission
from .models import UserRole


class IsCustomer(BasePermission):
    """يسمح فقط للعملاء المسجّلين"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == UserRole.CUSTOMER


class IsProvider(BasePermission):
    """يسمح فقط لمقدمي الخدمة (الحرفيين)"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == UserRole.PROVIDER


class IsAdmin(BasePermission):
    """يسمح لمدير المنصة أو المشرف العام"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.role == UserRole.ADMIN or request.user.is_superuser
        )


class IsCustomerOrProvider(BasePermission):
    """يسمح للعميل أو الحرفي — مثل المحادثات المشتركة"""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in (
            UserRole.CUSTOMER, UserRole.PROVIDER
        )
