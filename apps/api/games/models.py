from django.conf import settings
from django.db import models


class Challenge(models.Model):
    class Category(models.TextChoices):
        ONE_LINER = "one_liner", "One-liner"
        RIDDLE = "riddle", "Riddle"
        SCENARIO = "scenario", "Funny scenario"
        CAMPUS = "campus", "Campus life"

    class Difficulty(models.TextChoices):
        EASY = "easy", "Easy"
        MEDIUM = "medium", "Medium"
        HARD = "hard", "Hard"

    title = models.CharField(max_length=120)
    prompt = models.TextField()
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.ONE_LINER)
    difficulty = models.CharField(max_length=10, choices=Difficulty.choices, default=Difficulty.MEDIUM)
    time_limit_seconds = models.PositiveSmallIntegerField(default=15)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("sort_order", "id")

    def __str__(self):
        return self.title


class PlayerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="player_profile")
    campus_name = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} profile"


class GameResult(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="game_results")
    game_code = models.CharField(max_length=40, default="dont_laugh", db_index=True)
    rounds_played = models.PositiveSmallIntegerField(default=5)
    rounds_survived = models.PositiveSmallIntegerField()
    score = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        indexes = [models.Index(fields=("game_code", "-score"), name="game_score_rank_idx")]

    def __str__(self):
        return f"{self.user.username}: {self.score} points"



def generate_room_code():
    import secrets
    import string

    alphabet = string.ascii_uppercase + "23456789"
    return "".join(secrets.choice(alphabet) for _ in range(6))


class GameRoom(models.Model):
    class Status(models.TextChoices):
        WAITING = "waiting", "Waiting"
        PLAYING = "playing", "Playing"
        COMPLETED = "completed", "Completed"

    code = models.CharField(max_length=6, unique=True, default=generate_room_code)
    host = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="hosted_game_rooms")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.WAITING)
    max_players = models.PositiveSmallIntegerField(default=8)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return f"Room {self.code}"


class RoomMembership(models.Model):
    room = models.ForeignKey(GameRoom, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="room_memberships")
    joined_at = models.DateTimeField(auto_now_add=True)
    is_ready = models.BooleanField(default=False)

    class Meta:
        ordering = ("joined_at",)
        constraints = [
            models.UniqueConstraint(fields=("room", "user"), name="unique_room_player"),
        ]

    def __str__(self):
        return f"{self.user.username} in {self.room.code}"
