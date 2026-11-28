from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'name', 'wallet_balance', 'verification_status', 'is_banned', 'is_staff')
    list_filter = ('is_banned', 'verification_status', 'is_staff', 'is_superuser')
    search_fields = ('username', 'email', 'name')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Freelance Profile', {
            'fields': (
                'name', 'roles', 'profile_picture', 'bio', 'skills', 'education', 
                'languages', 'country', 'wallet_balance', 'verification_status', 
                'verification_document', 'is_top_rated', 'referral_code', 'referred_by',
                'is_banned', 'banned_reason', 'banned_at'
            )
        }),
    )
