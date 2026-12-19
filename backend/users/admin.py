from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering=("email",); list_display=("email","full_name","role","approval_status","is_active")
    fieldsets=((None,{"fields":("email","password")}),("Profile",{"fields":("full_name","role","approval_status")}),("Permissions",{"fields":("is_active","is_staff","is_superuser","groups","user_permissions")}))
    add_fieldsets=((None,{"classes":("wide",),"fields":("email","full_name","password1","password2")}),)
