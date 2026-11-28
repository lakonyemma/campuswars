from django.contrib import admin
from .models import Challenge


@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "difficulty", "time_limit_seconds", "is_active", "sort_order")
    list_filter = ("category", "difficulty", "is_active")
    search_fields = ("title", "prompt")
    list_editable = ("is_active", "sort_order")
