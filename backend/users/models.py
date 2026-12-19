from django.contrib.auth.models import AbstractBaseUser,PermissionsMixin,BaseUserManager
from django.db import models
class UserManager(BaseUserManager):
    def create_user(self,email,full_name,password=None,**extra):
        if not email: raise ValueError("Email is required")
        user=self.model(email=self.normalize_email(email),full_name=full_name,**extra); user.set_password(password); user.save(using=self._db); return user
    def create_superuser(self,email,full_name="Administrator",password=None,**extra):
        extra.update(role="ADMIN",approval_status="APPROVED",is_staff=True,is_superuser=True,is_active=True); return self.create_user(email,full_name,password,**extra)
class User(AbstractBaseUser,PermissionsMixin):
    class Role(models.TextChoices): USER="USER","User"; ADMIN="ADMIN","Admin"
    class Approval(models.TextChoices): PENDING="PENDING","Pending"; APPROVED="APPROVED","Approved"; REJECTED="REJECTED","Rejected"
    full_name=models.CharField(max_length=200); email=models.EmailField(unique=True)
    role=models.CharField(max_length=10,choices=Role.choices,default=Role.USER)
    approval_status=models.CharField(max_length=10,choices=Approval.choices,default=Approval.PENDING)
    is_active=models.BooleanField(default=True); is_staff=models.BooleanField(default=False); created_at=models.DateTimeField(auto_now_add=True)
    objects=UserManager(); USERNAME_FIELD="email"; REQUIRED_FIELDS=["full_name"]
    def __str__(self): return self.email
