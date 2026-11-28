from django.db.models import Count, Sum
from rest_framework import generics, permissions
from rest_framework.response import Response
from .models import Challenge, GameResult, PlayerProfile
from .serializers import ChallengeSerializer, GameResultSerializer, PlayerProfileSerializer, RegisterSerializer


class ChallengeListView(generics.ListAPIView):
    serializer_class = ChallengeSerializer
    permission_classes = (permissions.AllowAny,)

    def get_queryset(self):
        queryset = Challenge.objects.filter(is_active=True)
        category = self.request.query_params.get("category")
        difficulty = self.request.query_params.get("difficulty")
        if category:
            queryset = queryset.filter(category=category)
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)
        return queryset


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = (permissions.AllowAny,)


class MyProfileView(generics.RetrieveAPIView):
    serializer_class = PlayerProfileSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_object(self):
        profile, _ = PlayerProfile.objects.get_or_create(user=self.request.user)
        return profile


class GameResultCreateView(generics.CreateAPIView):
    serializer_class = GameResultSerializer
    permission_classes = (permissions.IsAuthenticated,)


class MyGameResultsView(generics.ListAPIView):
    serializer_class = GameResultSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        return GameResult.objects.filter(user=self.request.user)


class PlayerLeaderboardView(generics.GenericAPIView):
    permission_classes = (permissions.AllowAny,)

    def get(self, request):
        rows = (
            PlayerProfile.objects.select_related("user")
            .annotate(total_points=Sum("user__game_results__score"))
            .filter(total_points__isnull=False)
            .order_by("-total_points", "user__username")[:50]
        )
        return Response([
            {"username": row.user.username, "campus_name": row.campus_name, "total_points": row.total_points or 0}
            for row in rows
        ])



class CampusLeaderboardView(generics.GenericAPIView):
    permission_classes = (permissions.AllowAny,)

    def get(self, request):
        rows = (
            PlayerProfile.objects.exclude(campus_name="")
            .values("campus_name")
            .annotate(total_points=Sum("user__game_results__score"), player_count=Count("user_id", distinct=True))
            .filter(total_points__isnull=False)
            .order_by("-total_points", "campus_name")[:50]
        )
        return Response(list(rows))
