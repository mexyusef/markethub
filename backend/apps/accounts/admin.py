from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User, UserProfile, Address


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom user admin"""
    
    list_display = ['email', 'first_name', 'last_name', 'is_staff', 'is_active', 'created_at']
    list_filter = ['is_staff', 'is_superuser', 'is_active', 'newsletter_subscription', 'created_at']
    search_fields = ['email', 'first_name', 'last_name', 'username']
    ordering = ['-created_at']
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Personal info'), {
            'fields': ('first_name', 'last_name', 'email', 'phone', 'date_of_birth', 'avatar', 'bio')
        }),
        (_('Address'), {
            'fields': ('address_line_1', 'address_line_2', 'city', 'state', 'postal_code', 'country'),
            'classes': ('collapse',)
        }),
        (_('Preferences'), {
            'fields': ('newsletter_subscription', 'email_notifications'),
            'classes': ('collapse',)
        }),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'classes': ('collapse',)
        }),
        (_('Important dates'), {
            'fields': ('last_login', 'date_joined', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'first_name', 'last_name', 'password1', 'password2'),
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at', 'last_login', 'date_joined']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('profile')


class AddressInline(admin.TabularInline):
    """Inline admin for user addresses"""
    model = Address
    extra = 0
    fields = ['type', 'first_name', 'last_name', 'city', 'country', 'is_default']
    readonly_fields = ['created_at']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """User profile admin"""
    
    list_display = ['user', 'preferred_currency', 'preferred_language', 'login_count', 'created_at']
    list_filter = ['preferred_currency', 'preferred_language', 'sms_notifications', 'push_notifications']
    search_fields = ['user__email', 'user__first_name', 'user__last_name']
    readonly_fields = ['created_at', 'updated_at', 'login_count', 'last_login_ip']
    
    fieldsets = (
        (_('User'), {'fields': ('user',)}),
        (_('Social Media'), {
            'fields': ('website', 'facebook', 'twitter', 'instagram', 'linkedin'),
            'classes': ('collapse',)
        }),
        (_('Preferences'), {
            'fields': ('preferred_currency', 'preferred_language', 'sms_notifications', 'push_notifications')
        }),
        (_('Analytics'), {
            'fields': ('last_login_ip', 'login_count'),
            'classes': ('collapse',)
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    """Address admin"""
    
    list_display = ['user', 'type', 'full_name', 'city', 'country', 'is_default', 'created_at']
    list_filter = ['type', 'is_default', 'country', 'created_at']
    search_fields = ['user__email', 'first_name', 'last_name', 'city', 'country']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        (_('User'), {'fields': ('user', 'type', 'is_default')}),
        (_('Contact Information'), {
            'fields': ('first_name', 'last_name', 'company', 'phone')
        }),
        (_('Address'), {
            'fields': ('address_line_1', 'address_line_2', 'city', 'state', 'postal_code', 'country')
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')
