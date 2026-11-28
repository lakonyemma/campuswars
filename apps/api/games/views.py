from rest_framework import generics
from rest_framework.permissions import AllowAny
from .models import Challenge
from .serializers import ChallengeSerializer


class ChallengeListView(generics.ListAPIView):
    serializer_class = ChallengeSerializer
    permission_classes = (AllowAny,)

    def get_queryset(self):
        queryset = Challenge.objects.filter(is_active=True)
        category = self.request.query_params.get("category")
        difficulty = self.request.query_params.get("difficulty")
        if category:
            queryset = queryset.filter(category=category)
        if difficulty:
            queryset = queryset.filter(difficulty=difficulty)
        return queryset
