from django.contrib import admin
from .models import Challenge, GameResult, GameRoom, PlayerProfile, RoomMembership, RoomMatchRound, RoomRoundAnswer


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



@admin.register(GameRoom)
class GameRoomAdmin(admin.ModelAdmin):
    list_display = ("code", "host", "status", "max_players", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("code", "host__username")


@admin.register(RoomMembership)
class RoomMembershipAdmin(admin.ModelAdmin):
    list_display = ("room", "user", "joined_at")
    search_fields = ("room__code", "user__username")


@admin.register(RoomMatchRound)
class RoomMatchRoundAdmin(admin.ModelAdmin):
    list_display = ("room", "round_number", "challenge", "started_at", "deadline_at", "completed_at")
    list_filter = ("round_number",)


@admin.register(RoomRoundAnswer)
class RoomRoundAnswerAdmin(admin.ModelAdmin):
    list_display = ("match_round", "membership", "survived", "points", "submitted_at")
    list_filter = ("survived",)
