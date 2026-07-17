from django.contrib import admin
from .models import CustomUser, Company, UserProfile

# Register your models here.
@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('id', 'email', 'company', 'is_staff', 'is_active')
    search_fields = ('id', 'email')
    list_filter = ('is_staff', 'is_active', 'company')
    
    
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'full_name', 'phone_number')
    search_fields = ('id', 'full_name')