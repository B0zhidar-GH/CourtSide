from django.contrib import admin
from .models import Notification, NotificationTask

# Register your models here.

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['recipient', 'message', 'is_read', 'created_at']

@admin.register(NotificationTask)
class NotificationTaskAdmin(admin.ModelAdmin):
    list_display = ['recipient', 'message', 'status', 'created_at', 'processed_at', 'error_message']