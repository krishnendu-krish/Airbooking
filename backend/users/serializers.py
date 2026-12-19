from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.exceptions import InvalidToken
from rest_framework_simplejwt.settings import api_settings
from .models import User
class RegisterSerializer(serializers.ModelSerializer):
    password=serializers.CharField(write_only=True,validators=[validate_password])
    class Meta: model=User; fields=["id","full_name","email","password"]; read_only_fields=["id"]
    def create(self,validated_data): return User.objects.create_user(**validated_data,approval_status="PENDING")
class LoginTokenSerializer(TokenObtainPairSerializer):
    def validate(self,attrs):
        user=User.objects.filter(email__iexact=attrs.get(self.username_field,"")).first()
        if user and user.approval_status=="PENDING": raise serializers.ValidationError({"detail":"Account is pending administrator approval."})
        if user and user.approval_status=="REJECTED": raise serializers.ValidationError({"detail":"Account registration was rejected."})
        data=super().validate(attrs)
        if not self.user.is_active: raise serializers.ValidationError({"detail":"Account is inactive."})
        return data
class ApprovedTokenRefreshSerializer(TokenRefreshSerializer):
    def validate(self,attrs):
        from rest_framework_simplejwt.tokens import RefreshToken
        token=RefreshToken(attrs["refresh"])
        user_id=token.get(api_settings.USER_ID_CLAIM)
        user=User.objects.filter(**{api_settings.USER_ID_FIELD:user_id}).first()
        if not user or not user.is_active or user.approval_status!="APPROVED":
            raise InvalidToken("This account is no longer approved to sign in.")
        return super().validate(attrs)
class UserSerializer(serializers.ModelSerializer):
    class Meta: model=User; fields=["id","full_name","email","role","approval_status","is_active","created_at"]
class AdminUserSerializer(serializers.ModelSerializer):
    class Meta:
        model=User; fields=["id","full_name","email","role","approval_status","is_active","created_at"]
        read_only_fields=["id","full_name","email","role","approval_status","created_at"]
    def validate_is_active(self,value):
        if value or not self.instance:
            return value
        actor=self.context["request"].user
        if actor.pk==self.instance.pk:
            raise serializers.ValidationError("You cannot deactivate your own administrator account.")
        if self.instance.role==User.Role.ADMIN and self.instance.is_staff:
            active_admins=User.objects.filter(role=User.Role.ADMIN,is_staff=True,is_active=True,approval_status=User.Approval.APPROVED).count()
            if active_admins<=1:
                raise serializers.ValidationError("The last active administrator cannot be deactivated.")
        return value
