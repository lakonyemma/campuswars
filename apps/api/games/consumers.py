from datetime import timedelta

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from rest_framework_simplejwt.tokens import AccessToken

from .models import (
    Challenge, GameResult, GameRoom, RoomMembership,
    RoomMatchRound, RoomRoundAnswer,
)

User = get_user_model()
MATCH_ROUNDS = 5
POINTS_PER_SURVIVED_ROUND = 100


class RoomConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.code = self.scope["url_route"]["kwargs"]["code"].upper()
        self.group_name = f"room_{self.code}"
        self.user = None
        await self.accept()
        await self.send_json({"type": "connection.ready", "message": "Authenticate to join this room."})

    async def disconnect(self, close_code):
        if self.user:
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive_json(self, content, **kwargs):
        event = content.get("type")
        if self.user is None:
            if event != "auth":
                await self.send_json({"type": "auth.required", "message": "Send an access token first."})
                return
            try:
                self.user = await self.user_from_token(content.get("token", ""))
            except Exception:
                await self.send_json({"type": "auth.error", "message": "Your session is invalid or expired."})
                await self.close(code=4401)
                return
            if not await self.is_room_member():
                await self.send_json({"type": "room.error", "message": "Join this room before opening its live connection."})
                await self.close(code=4403)
                return
            await self.channel_layer.group_add(self.group_name, self.channel_name)
            await self.send_room_state()
            return

        if event == "player.ready":
            await self.update_ready(bool(content.get("ready", False)))
            await self.broadcast_room_state()
        elif event == "game.start":
            error = await self.start_room()
            if error:
                await self.send_json({"type": "room.error", "message": error})
            await self.broadcast_room_state()
        elif event == "round.answer":
            result = await self.submit_answer(bool(content.get("survived", False)))
            if result:
                await self.send_json({"type": "room.error", "message": result})
            await self.broadcast_room_state()
        else:
            await self.send_json({"type": "room.error", "message": "Unsupported room event."})

    async def room_state(self, event):
        await self.send_json({"type": "room.state", **event["payload"]})

    async def send_room_state(self):
        await self.send_json({"type": "room.state", **await self.get_room_state()})

    async def broadcast_room_state(self):
        payload = await self.get_room_state()
        await self.channel_layer.group_send(self.group_name, {"type": "room_state", "payload": payload})

    @database_sync_to_async
    def user_from_token(self, raw_token):
        token = AccessToken(raw_token)
        return User.objects.get(pk=token["user_id"], is_active=True)

    @database_sync_to_async
    def is_room_member(self):
        return RoomMembership.objects.filter(room__code=self.code, user=self.user).exists()

    @database_sync_to_async
    def update_ready(self, ready):
        RoomMembership.objects.filter(room__code=self.code, user=self.user, room__status=GameRoom.Status.WAITING).update(is_ready=ready)

    @database_sync_to_async
    def get_room_state(self):
        room = GameRoom.objects.get(code=self.code)
        memberships = list(room.memberships.select_related("user").order_by("joined_at"))
        current = room.match_rounds.filter(round_number=room.current_round).select_related("challenge").first()
        answers = list(current.answers.select_related("membership__user")) if current else []
        totals = {}
        for answer in room.match_rounds.values("answers__membership__user__username").annotate(total=__import__("django.db.models", fromlist=["Sum"]).Sum("answers__points")):
            if answer["answers__membership__user__username"]:
                totals[answer["answers__membership__user__username"]] = answer["total"] or 0
        return {
            "code": room.code,
            "status": room.status,
            "max_players": room.max_players,
            "host_username": room.host.username,
            "players": [m.user.username for m in memberships],
            "ready_players": [m.user.username for m in memberships if m.is_ready],
            "player_count": len(memberships),
            "current_round": room.current_round,
            "round_total": MATCH_ROUNDS,
            "challenge": ({
                "title": current.challenge.title,
                "prompt": current.challenge.prompt,
                "category": current.challenge.category,
                "time_limit_seconds": current.challenge.time_limit_seconds,
                "deadline_at": current.deadline_at.isoformat(),
            } if current else None),
            "answered_players": [a.membership.user.username for a in answers],
            "scores": totals,
            "round_complete": bool(current and current.completed_at),
        }

    @database_sync_to_async
    def start_room(self):
        with transaction.atomic():
            room = GameRoom.objects.select_for_update().get(code=self.code)
            if room.host_id != self.user.id:
                return "Only the room host can start the match."
            if room.status != GameRoom.Status.WAITING:
                return "This room has already started."
            members = list(RoomMembership.objects.select_for_update().filter(room=room))
            if len(members) < 2:
                return "At least two players are required to start."
            if any(not member.is_ready for member in members):
                return "Every player must be ready before the host starts."
            challenges = list(Challenge.objects.filter(is_active=True).order_by("?")[:MATCH_ROUNDS])
            if len(challenges) < MATCH_ROUNDS:
                return "The game needs at least five active challenges before it can start."
            now = timezone.now()
            for number, challenge in enumerate(challenges, start=1):
                RoomMatchRound.objects.create(
                    room=room, round_number=number, challenge=challenge,
                    started_at=now, deadline_at=now + timedelta(seconds=challenge.time_limit_seconds),
                )
            room.status = GameRoom.Status.PLAYING
            room.current_round = 1
            room.save(update_fields=("status", "current_round"))
        return None

    @database_sync_to_async
    def submit_answer(self, survived):
        with transaction.atomic():
            room = GameRoom.objects.select_for_update().get(code=self.code)
            if room.status != GameRoom.Status.PLAYING or not room.current_round:
                return "There is no active round to answer."
            membership = RoomMembership.objects.get(room=room, user=self.user)
            current = RoomMatchRound.objects.select_for_update().get(room=room, round_number=room.current_round)
            if current.completed_at:
                return "This round has already ended."
            now = timezone.now()
            if now > current.deadline_at:
                self._complete_round(room, current, now, timed_out=True)
                return "The round timer expired. The match has moved on."
            if RoomRoundAnswer.objects.filter(match_round=current, membership=membership).exists():
                return "You have already submitted an answer for this round."
            RoomRoundAnswer.objects.create(
                match_round=current, membership=membership, survived=survived,
                points=POINTS_PER_SURVIVED_ROUND if survived else 0,
            )
            if current.answers.count() >= room.memberships.count():
                self._complete_round(room, current, now)
        return None

    def _complete_round(self, room, current, now, timed_out=False):
        members = list(RoomMembership.objects.select_for_update().filter(room=room))
        if timed_out:
            existing = set(current.answers.values_list("membership_id", flat=True))
            RoomRoundAnswer.objects.bulk_create([
                RoomRoundAnswer(match_round=current, membership=member, survived=False, points=0)
                for member in members if member.id not in existing
            ])
        current.completed_at = now
        current.save(update_fields=("completed_at",))
        if current.round_number < MATCH_ROUNDS:
            next_round = RoomMatchRound.objects.select_for_update().get(room=room, round_number=current.round_number + 1)
            next_round.started_at = now
            next_round.deadline_at = now + timedelta(seconds=next_round.challenge.time_limit_seconds)
            next_round.save(update_fields=("started_at", "deadline_at"))
            room.current_round = next_round.round_number
            room.save(update_fields=("current_round",))
        else:
            for member in members:
                survived = RoomRoundAnswer.objects.filter(
                    membership=member, match_round__room=room, survived=True
                ).count()
                GameResult.objects.create(
                    user=member.user, game_code="dont_laugh", rounds_played=MATCH_ROUNDS,
                    rounds_survived=survived, score=survived * POINTS_PER_SURVIVED_ROUND,
                )
            room.status = GameRoom.Status.COMPLETED
            room.save(update_fields=("status",))
