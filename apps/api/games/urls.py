from django.urls import path
from .views import ChallengeListView, GameResultCreateView, MyGameResultsView, MyProfileView, PlayerLeaderboardView, CampusLeaderboardView, RegisterView

urlpatterns = [
    path("challenges/", ChallengeListView.as_view(), name="challenge-list"),
    path("register/", RegisterView.as_view(), name="player-register"),
    path("profile/", MyProfileView.as_view(), name="player-profile"),
    path("results/", GameResultCreateView.as_view(), name="game-result-create"),
    path("my-results/", MyGameResultsView.as_view(), name="my-game-results"),
    path("leaderboard/", PlayerLeaderboardView.as_view(), name="player-leaderboard"),
    path("campus-leaderboard/", CampusLeaderboardView.as_view(), name="campus-leaderboard"),
]
