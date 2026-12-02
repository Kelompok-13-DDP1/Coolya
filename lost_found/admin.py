from django.contrib import admin

from .models import LostFoundItem


@admin.register(LostFoundItem)
class LostFoundItemAdmin(admin.ModelAdmin):
    list_display = ("title", "kind", "category", "location", "status", "reporter", "created_at")
    list_filter = ("kind", "status", "category")
    search_fields = ("title", "description", "location", "reporter__username")
    readonly_fields = ("created_at", "updated_at")