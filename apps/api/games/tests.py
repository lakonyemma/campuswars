from django.test import TestCase
from rest_framework.test import APIClient
from .models import Challenge


class ChallengeListTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        Challenge.objects.create(
            title="Active prompt",
            prompt="A deliberately silly test prompt.",
            category=Challenge.Category.ONE_LINER,
            difficulty=Challenge.Difficulty.EASY,
            is_active=True,
        )
        Challenge.objects.create(
            title="Hidden prompt",
            prompt="This should not be returned.",
            is_active=False,
        )

    def test_active_challenges_are_public(self):
        response = self.client.get("/api/games/challenges/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["title"], "Active prompt")

    def test_category_filter(self):
        response = self.client.get("/api/games/challenges/?category=one_liner")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
