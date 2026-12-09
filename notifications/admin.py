from django.contrib import admin

from .models import Reminder


@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "remind_at", "status")
    list_filter = ("status",)
    search_fields = ("title", "user__username")
    readonly_fields = ("created_at",)
