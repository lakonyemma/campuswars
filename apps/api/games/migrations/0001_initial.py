# Generated for the initial Campus Wars challenge catalogue.
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Challenge",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=120)),
                ("prompt", models.TextField()),
                ("category", models.CharField(choices=[("one_liner", "One-liner"), ("riddle", "Riddle"), ("scenario", "Funny scenario"), ("campus", "Campus life")], default="one_liner", max_length=20)),
                ("difficulty", models.CharField(choices=[("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")], default="medium", max_length=10)),
                ("time_limit_seconds", models.PositiveSmallIntegerField(default=15)),
                ("is_active", models.BooleanField(default=True)),
                ("sort_order", models.PositiveIntegerField(default=0)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ("sort_order", "id")},
        ),
    ]
