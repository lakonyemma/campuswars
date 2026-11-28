from django.contrib import admin
from .models import Challenge, GameResult, PlayerProfile


@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "difficulty", "time_limit_seconds", "is_active", "sort_order")
    list_filter = ("category", "difficulty", "is_active")
    search_fields = ("title", "prompt")
    list_editable = ("is_active", "sort_order")


@admin.register(PlayerProfile)
class PlayerProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "campus_name", "created_at")
    search_fields = ("user__username", "user__email", "campus_name")


@admin.register(GameResult)
class GameResultAdmin(admin.ModelAdmin):
    list_display = ("user", "game_code", "score", "rounds_survived", "created_at")
    list_filter = ("game_code", "created_at")
    search_fields = ("user__username",)
    readonly_fields = ("created_at",)
