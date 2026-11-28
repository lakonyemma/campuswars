import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("games", "0004_roommembership_is_ready"),
    ]

    operations = [
        migrations.AddField(
            model_name="gameroom",
            name="current_round",
            field=models.PositiveSmallIntegerField(default=0),
        ),
        migrations.CreateModel(
            name="RoomMatchRound",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("round_number", models.PositiveSmallIntegerField()),
                ("started_at", models.DateTimeField()),
                ("deadline_at", models.DateTimeField()),
                ("completed_at", models.DateTimeField(blank=True, null=True)),
                ("challenge", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="room_rounds", to="games.challenge")),
                ("room", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="match_rounds", to="games.gameroom")),
            ],
            options={"ordering": ("round_number",)},
        ),
        migrations.AddConstraint(
            model_name="roommatchround",
            constraint=models.UniqueConstraint(fields=("room", "round_number"), name="unique_room_round"),
        ),
        migrations.CreateModel(
            name="RoomRoundAnswer",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("survived", models.BooleanField()),
                ("points", models.PositiveSmallIntegerField(default=0)),
                ("submitted_at", models.DateTimeField(auto_now_add=True)),
                ("match_round", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="answers", to="games.roommatchround")),
                ("membership", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="round_answers", to="games.roommembership")),
            ],
            options={"ordering": ("submitted_at",)},
        ),
        migrations.AddConstraint(
            model_name="roomroundanswer",
            constraint=models.UniqueConstraint(fields=("match_round", "membership"), name="unique_round_player_answer"),
        ),
    ]
