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
