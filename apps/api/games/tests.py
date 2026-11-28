from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Challenge, GameResult, GameRoom, PlayerProfile, RoomMembership

User = get_user_model()


class ChallengeListTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        Challenge.objects.create(title="Active prompt", prompt="A deliberately silly test prompt.", category=Challenge.Category.ONE_LINER, difficulty=Challenge.Difficulty.EASY, is_active=True)
        Challenge.objects.create(title="Hidden prompt", prompt="This should not be returned.", is_active=False)

    def test_active_challenges_are_public(self):
        response = self.client.get("/api/games/challenges/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["title"], "Active prompt")

    def test_category_filter(self):
        response = self.client.get("/api/games/challenges/?category=one_liner")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)


class PlayerAccountTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_registration_creates_user_and_profile(self):
        response = self.client.post("/api/games/register/", {"username": "emma_player", "email": "emma@example.com", "password": "A-strong-password-927!", "campus_name": "Makerere University"}, format="json")
        self.assertEqual(response.status_code, 201)
        user = User.objects.get(username="emma_player")
        self.assertTrue(user.check_password("A-strong-password-927!"))
        self.assertEqual(user.player_profile.campus_name, "Makerere University")

    def test_registration_rejects_duplicate_email(self):
        User.objects.create_user(username="first", email="same@example.com", password="A-strong-password-927!")
        response = self.client.post("/api/games/register/", {"username": "second", "email": "SAME@example.com", "password": "A-strong-password-927!"}, format="json")
        self.assertEqual(response.status_code, 400)

    def test_game_result_requires_authentication(self):
        response = self.client.post("/api/games/results/", {"rounds_played": 5, "rounds_survived": 3}, format="json")
        self.assertEqual(response.status_code, 401)

    def test_authenticated_game_result_computes_score_on_server(self):
        user = User.objects.create_user(username="scorer", password="A-strong-password-927!")
        self.client.force_authenticate(user=user)
        response = self.client.post("/api/games/results/", {"rounds_played": 5, "rounds_survived": 4, "score": 999999}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["score"], 400)
        self.assertEqual(GameResult.objects.get(user=user).score, 400)

    def test_result_rejects_invalid_round_counts(self):
        user = User.objects.create_user(username="invalid", password="A-strong-password-927!")
        self.client.force_authenticate(user=user)
        response = self.client.post("/api/games/results/", {"rounds_played": 5, "rounds_survived": 6}, format="json")
        self.assertEqual(response.status_code, 400)

    def test_player_can_read_own_results_and_public_leaderboard(self):
        user = User.objects.create_user(username="leader", password="A-strong-password-927!")
        PlayerProfile.objects.create(user=user, campus_name="Kyambogo University")
        GameResult.objects.create(user=user, rounds_played=5, rounds_survived=5, score=500)
        self.client.force_authenticate(user=user)
        own = self.client.get("/api/games/my-results/")
        board = self.client.get("/api/games/leaderboard/")
        self.assertEqual(own.status_code, 200)
        self.assertEqual(len(own.data), 1)
        self.assertEqual(board.status_code, 200)
        self.assertEqual(board.data[0]["total_points"], 500)


class CampusLeaderboardTests(TestCase):
    def test_campus_totals_are_aggregated(self):
        first = User.objects.create_user(username="campus_one", password="A-strong-password-927!")
        second = User.objects.create_user(username="campus_two", password="A-strong-password-927!")
        PlayerProfile.objects.create(user=first, campus_name="Makerere University")
        PlayerProfile.objects.create(user=second, campus_name="Makerere University")
        GameResult.objects.create(user=first, rounds_played=5, rounds_survived=4, score=400)
        GameResult.objects.create(user=second, rounds_played=5, rounds_survived=3, score=300)
        response = APIClient().get("/api/games/campus-leaderboard/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["campus_name"], "Makerere University")
        self.assertEqual(response.data[0]["total_points"], 700)
        self.assertEqual(response.data[0]["player_count"], 2)


class MultiplayerRoomTests(TestCase):
    def setUp(self):
        self.host = User.objects.create_user(username="room_host", password="A-strong-password-927!")
        self.guest = User.objects.create_user(username="room_guest", password="A-strong-password-927!")
        self.client = APIClient()

    def test_authenticated_player_can_create_room(self):
        self.client.force_authenticate(user=self.host)
        response = self.client.post("/api/games/rooms/", {"max_players": 4}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["player_count"], 1)
        self.assertEqual(response.data["host_username"], "room_host")

    def test_player_can_join_room_and_repeat_join_is_safe(self):
        from .models import GameRoom, RoomMembership
        room = GameRoom.objects.create(host=self.host, max_players=3)
        RoomMembership.objects.create(room=room, user=self.host)
        self.client.force_authenticate(user=self.guest)
        first = self.client.post("/api/games/rooms/join/", {"code": room.code.lower()}, format="json")
        second = self.client.post("/api/games/rooms/join/", {"code": room.code}, format="json")
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(RoomMembership.objects.filter(room=room).count(), 2)

    def test_full_room_rejects_additional_player(self):
        from .models import GameRoom, RoomMembership
        room = GameRoom.objects.create(host=self.host, max_players=2)
        RoomMembership.objects.create(room=room, user=self.host)
        other = User.objects.create_user(username="already_in", password="A-strong-password-927!")
        RoomMembership.objects.create(room=room, user=other)
        self.client.force_authenticate(user=self.guest)
        response = self.client.post("/api/games/rooms/join/", {"code": room.code}, format="json")
        self.assertEqual(response.status_code, 400)

    def test_room_detail_is_only_visible_to_members(self):
        from .models import GameRoom, RoomMembership
        room = GameRoom.objects.create(host=self.host)
        RoomMembership.objects.create(room=room, user=self.host)
        self.client.force_authenticate(user=self.guest)
        response = self.client.get(f"/api/games/rooms/{room.code}/")
        self.assertEqual(response.status_code, 404)


from channels.db import database_sync_to_async
from channels.testing import WebsocketCommunicator
from rest_framework_simplejwt.tokens import RefreshToken
from config.asgi import application
from django.test import TransactionTestCase


class RoomWebSocketTests(TransactionTestCase):
    async def test_authenticated_player_can_toggle_ready(self):
        host = await database_sync_to_async(User.objects.create_user)(username="socket_host", password="A-strong-password-927!")
        room = await database_sync_to_async(GameRoom.objects.create)(host=host)
        await database_sync_to_async(RoomMembership.objects.create)(room=room, user=host)
        token = await database_sync_to_async(lambda: str(RefreshToken.for_user(host).access_token))()
        communicator = WebsocketCommunicator(application, f"/ws/rooms/{room.code}/")
        connected, _ = await communicator.connect()
        self.assertTrue(connected)
        greeting = await communicator.receive_json_from()
        self.assertEqual(greeting["type"], "connection.ready")
        await communicator.send_json_to({"type": "auth", "token": token})
        initial = await communicator.receive_json_from()
        self.assertEqual(initial["type"], "room.state")
        await communicator.send_json_to({"type": "player.ready", "ready": True})
        updated = await communicator.receive_json_from()
        self.assertIn("socket_host", updated["ready_players"])
        await communicator.disconnect()

    async def test_host_can_start_when_all_members_are_ready(self):
        host = await database_sync_to_async(User.objects.create_user)(username="socket_captain", password="A-strong-password-927!")
        guest = await database_sync_to_async(User.objects.create_user)(username="socket_guest", password="A-strong-password-927!")
        room = await database_sync_to_async(GameRoom.objects.create)(host=host)
        await database_sync_to_async(RoomMembership.objects.create)(room=room, user=host, is_ready=True)
        await database_sync_to_async(RoomMembership.objects.create)(room=room, user=guest, is_ready=True)
        for index in range(5):
            await database_sync_to_async(Challenge.objects.create)(
                title=f"Start challenge {index + 1}", prompt=f"Prompt {index + 1}",
                time_limit_seconds=30, is_active=True,
            )
        token = await database_sync_to_async(lambda: str(RefreshToken.for_user(host).access_token))()
        communicator = WebsocketCommunicator(application, f"/ws/rooms/{room.code}/")
        connected, _ = await communicator.connect()
        self.assertTrue(connected)
        await communicator.receive_json_from()
        await communicator.send_json_to({"type": "auth", "token": token})
        await communicator.receive_json_from()
        await communicator.send_json_to({"type": "game.start"})
        state = await communicator.receive_json_from()
        self.assertEqual(state["status"], "playing")
        await communicator.disconnect()


class MultiplayerMatchEngineTests(TransactionTestCase):
    async def test_match_runs_five_synchronized_rounds_and_records_scores(self):
        host = await database_sync_to_async(User.objects.create_user)(username="match_host", password="A-strong-password-927!")
        guest = await database_sync_to_async(User.objects.create_user)(username="match_guest", password="A-strong-password-927!")
        room = await database_sync_to_async(GameRoom.objects.create)(host=host)
        await database_sync_to_async(RoomMembership.objects.create)(room=room, user=host, is_ready=True)
        await database_sync_to_async(RoomMembership.objects.create)(room=room, user=guest, is_ready=True)
        for index in range(5):
            await database_sync_to_async(Challenge.objects.create)(
                title=f"Round {index + 1}", prompt=f"Funny prompt {index + 1}",
                time_limit_seconds=30, is_active=True,
            )
        host_token = await database_sync_to_async(lambda: str(RefreshToken.for_user(host).access_token))()
        guest_token = await database_sync_to_async(lambda: str(RefreshToken.for_user(guest).access_token))()
        host_socket = WebsocketCommunicator(application, f"/ws/rooms/{room.code}/")
        guest_socket = WebsocketCommunicator(application, f"/ws/rooms/{room.code}/")
        host_connected, _ = await host_socket.connect()
        guest_connected, _ = await guest_socket.connect()
        self.assertTrue(host_connected and guest_connected)
        await host_socket.receive_json_from()
        await guest_socket.receive_json_from()
        await host_socket.send_json_to({"type": "auth", "token": host_token})
        await guest_socket.send_json_to({"type": "auth", "token": guest_token})
        await host_socket.receive_json_from()
        await guest_socket.receive_json_from()
        await host_socket.send_json_to({"type": "game.start"})
        started = await host_socket.receive_json_from()
        self.assertEqual(started["status"], "playing")
        self.assertEqual(started["current_round"], 1)
        self.assertIsNotNone(started["challenge"])
        await guest_socket.receive_json_from()

        for round_number in range(1, 6):
            await host_socket.send_json_to({"type": "round.answer", "survived": round_number % 2 == 1})
            host_update = await host_socket.receive_json_from()
            await guest_socket.receive_json_from()
            if round_number < 5:
                self.assertEqual(host_update["current_round"], round_number)
            await guest_socket.send_json_to({"type": "round.answer", "survived": True})
            host_update = await host_socket.receive_json_from()
            guest_update = await guest_socket.receive_json_from()
            if round_number < 5:
                self.assertEqual(host_update["current_round"], round_number + 1)
                self.assertIsNotNone(host_update["challenge"])
            else:
                self.assertEqual(host_update["status"], "completed")
                self.assertEqual(guest_update["status"], "completed")

        results = await database_sync_to_async(lambda: list(GameResult.objects.filter(user__in=[host, guest]).order_by("user__username").values_list("user__username", "rounds_survived", "score")))()
        self.assertEqual(results, [("match_guest", 5, 500), ("match_host", 3, 300)])
        await host_socket.disconnect()
        await guest_socket.disconnect()

    async def test_start_requires_five_active_challenges(self):
        host = await database_sync_to_async(User.objects.create_user)(username="short_deck_host", password="A-strong-password-927!")
        guest = await database_sync_to_async(User.objects.create_user)(username="short_deck_guest", password="A-strong-password-927!")
        room = await database_sync_to_async(GameRoom.objects.create)(host=host)
        await database_sync_to_async(RoomMembership.objects.create)(room=room, user=host, is_ready=True)
        await database_sync_to_async(RoomMembership.objects.create)(room=room, user=guest, is_ready=True)
        token = await database_sync_to_async(lambda: str(RefreshToken.for_user(host).access_token))()
        socket = WebsocketCommunicator(application, f"/ws/rooms/{room.code}/")
        await socket.connect()
        await socket.receive_json_from()
        await socket.send_json_to({"type": "auth", "token": token})
        await socket.receive_json_from()
        await socket.send_json_to({"type": "game.start"})
        error = await socket.receive_json_from()
        self.assertEqual(error["type"], "room.error")
        state = await socket.receive_json_from()
        self.assertEqual(state["status"], "waiting")
        await socket.disconnect()
