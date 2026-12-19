from rest_framework.permissions import BasePermission
class IsApprovedUser(BasePermission):
    def has_permission(self,request,view): return bool(request.user and request.user.is_authenticated and request.user.is_active and request.user.approval_status=="APPROVED")
class IsAdminUserRole(BasePermission):
    def has_permission(self,request,view): return bool(request.user and request.user.is_authenticated and request.user.is_active and request.user.approval_status=="APPROVED" and request.user.role=="ADMIN" and request.user.is_staff)
