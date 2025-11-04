from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['payment_id', 'order', 'user', 'method', 'status', 'amount', 'created_at']
    list_filter = ['method', 'status', 'currency', 'created_at']
    search_fields = ['payment_id', 'order__order_number', 'user__email', 'external_payment_id']
    readonly_fields = ['payment_id', 'created_at', 'updated_at', 'completed_at']
    
    fieldsets = (
        ('Payment Information', {
            'fields': ('payment_id', 'order', 'user', 'method', 'status')
        }),
        ('Amount', {
            'fields': ('amount', 'currency')
        }),
        ('External Payment', {
            'fields': ('external_payment_id', 'external_payment_status'),
            'classes': ('collapse',)
        }),
        ('Additional Information', {
            'fields': ('notes', 'failure_reason'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'completed_at'),
            'classes': ('collapse',)
        }),
    )
