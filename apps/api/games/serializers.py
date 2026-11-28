from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers
from .models import Challenge, GameResult, PlayerProfile

User = get_user_model()


class ChallengeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Challenge
        fields = ("id", "title", "prompt", "category", "difficulty", "time_limit_seconds")


class RegisterSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, validators=[validate_password], style={"input_type": "password"})
    campus_name = serializers.CharField(max_length=120, required=False, allow_blank=True, trim_whitespace=True)

    class Meta:
        model = User
        fields = ("id", "username", "email", "password", "campus_name")
        read_only_fields = ("id",)

    def validate_email(self, value):
        email = value.strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return email

    @transaction.atomic
    def create(self, validated_data):
        campus_name = validated_data.pop("campus_name", "")
        user = User.objects.create_user(**validated_data)
        PlayerProfile.objects.create(user=user, campus_name=campus_name)
        return user


class PlayerProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = PlayerProfile
        fields = ("username", "email", "campus_name", "created_at")
        read_only_fields = fields


class GameResultSerializer(serializers.ModelSerializer):
    score = serializers.IntegerField(read_only=True)
    game_code = serializers.ChoiceField(choices=(("dont_laugh", "Don't Laugh"),), default="dont_laugh")

    class Meta:
        model = GameResult
        fields = ("id", "game_code", "rounds_played", "rounds_survived", "score", "created_at")
        read_only_fields = ("id", "score", "created_at")

    def validate(self, attrs):
        played = attrs.get("rounds_played", 5)
        survived = attrs.get("rounds_survived")
        if played != 5:
            raise serializers.ValidationError({"rounds_played": "A Don't Laugh match must contain exactly five rounds."})
        if survived is None or survived > played:
            raise serializers.ValidationError({"rounds_survived": "Survived rounds must be between zero and five."})
        return attrs

    def create(self, validated_data):
        validated_data["score"] = validated_data["rounds_survived"] * 100
        return GameResult.objects.create(user=self.context["request"].user, **validated_data)



from .models import GameRoom, RoomMembership


class GameRoomSerializer(serializers.ModelSerializer):
    host_username = serializers.CharField(source="host.username", read_only=True)
    players = serializers.SerializerMethodField()
    player_count = serializers.SerializerMethodField()
    ready_players = serializers.SerializerMethodField()
    current_username = serializers.SerializerMethodField()

    class Meta:
        model = GameRoom
        fields = ("code", "status", "max_players", "host_username", "players", "player_count", "ready_players", "current_username", "created_at")
        read_only_fields = ("code", "status", "host_username", "players", "player_count", "ready_players", "current_username", "created_at")

    def validate_max_players(self, value):
        if value < 2 or value > 8:
            raise serializers.ValidationError("Rooms must allow between 2 and 8 players.")
        return value

    def get_players(self, room):
        return [membership.user.username for membership in room.memberships.select_related("user")]

    def get_player_count(self, room):
        return room.memberships.count()

    def get_ready_players(self, room):
        return [membership.user.username for membership in room.memberships.select_related("user") if membership.is_ready]

    def get_current_username(self, room):
        request = self.context.get("request")
        return request.user.username if request and request.user.is_authenticated else None

    def create(self, validated_data):
        from django.db import transaction

        with transaction.atomic():
            room = GameRoom.objects.create(host=self.context["request"].user, **validated_data)
            RoomMembership.objects.create(room=room, user=self.context["request"].user)
        return room


class RoomJoinSerializer(serializers.Serializer):
    code = serializers.CharField(max_length=6, min_length=6)

    def validate_code(self, value):
        return value.strip().upper()
