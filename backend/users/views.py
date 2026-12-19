import logging
from rest_framework import generics
from django.db.models.deletion import ProtectedError
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny,IsAuthenticated
from .models import User
from .serializers import RegisterSerializer,LoginTokenSerializer,UserSerializer,AdminUserSerializer,ApprovedTokenRefreshSerializer
from .permissions import IsAdminUserRole,IsApprovedUser
from .tasks import send_activation_email
logger=logging.getLogger(__name__)
class RegisterView(generics.CreateAPIView):
    queryset=User.objects.all(); serializer_class=RegisterSerializer; permission_classes=[AllowAny]
class LoginView(APIView):
    permission_classes=[AllowAny]
    def post(self,request):
        serializer=LoginTokenSerializer(data=request.data,context={"request":request}); serializer.is_valid(raise_exception=True); return Response(serializer.validated_data)
class ApprovedTokenRefreshView(TokenRefreshView):
    serializer_class=ApprovedTokenRefreshSerializer
class ProfileView(generics.RetrieveAPIView):
    serializer_class=UserSerializer; permission_classes=[IsAuthenticated,IsApprovedUser]
    def get_object(self): return self.request.user
class PendingUsersView(generics.ListAPIView):
    serializer_class=UserSerializer; permission_classes=[IsAdminUserRole]
    def get_queryset(self): return User.objects.filter(approval_status="PENDING").order_by("created_at")
class AdminUserListView(generics.ListAPIView):
    serializer_class=AdminUserSerializer; permission_classes=[IsAdminUserRole]
    def get_queryset(self):
        queryset=User.objects.all().order_by("created_at")
        approval_status=self.request.query_params.get("approval_status")
        if approval_status:
            if approval_status not in User.Approval.values:
                from rest_framework.exceptions import ValidationError
                raise ValidationError({"approval_status":"Use PENDING, APPROVED, or REJECTED."})
            queryset=queryset.filter(approval_status=approval_status)
        return queryset
class AdminUserManageView(generics.RetrieveUpdateDestroyAPIView):
    queryset=User.objects.all(); serializer_class=AdminUserSerializer; permission_classes=[IsAdminUserRole]; http_method_names=["get","put","patch","delete","options"]
    def perform_destroy(self,instance):
        if instance.pk==self.request.user.pk:
            from rest_framework.exceptions import ValidationError
            raise ValidationError({"detail":"You cannot delete your own administrator account."})
        if instance.role==User.Role.ADMIN and instance.is_staff and instance.is_active:
            admins=User.objects.filter(role=User.Role.ADMIN,is_staff=True,is_active=True,approval_status=User.Approval.APPROVED).count()
            if admins<=1:
                from rest_framework.exceptions import ValidationError
                raise ValidationError({"detail":"The last active administrator cannot be deleted."})
        try: instance.delete()
        except ProtectedError:
            from rest_framework.exceptions import ValidationError
            raise ValidationError({"detail":"This user has bookings and cannot be deleted."})
class ApproveUserView(APIView):
    permission_classes=[IsAdminUserRole]
    def post(self,request,pk):
        user=generics.get_object_or_404(User,pk=pk)
        if user.approval_status=="REJECTED": return Response({"detail":"Rejected accounts cannot be approved."},status=400)
        if user.approval_status=="APPROVED":
            return Response({**UserSerializer(user).data,"activation_email_queued":False,"detail":"Account is already approved."})
        user.approval_status="APPROVED"; user.save(update_fields=["approval_status"])
        try:
            send_activation_email.delay(user.email,user.full_name)
        except Exception:
            logger.exception("Unable to queue activation email for approved user %s",user.pk)
            return Response({**UserSerializer(user).data,"activation_email_queued":False,"notification_warning":"Account approved, but the activation email could not be queued. Check Redis and the Celery worker."})
        return Response({**UserSerializer(user).data,"activation_email_queued":True})
class RejectUserView(APIView):
    permission_classes=[IsAdminUserRole]
    def post(self,request,pk):
        user=generics.get_object_or_404(User,pk=pk); user.approval_status="REJECTED"; user.save(update_fields=["approval_status"]); return Response(UserSerializer(user).data)
