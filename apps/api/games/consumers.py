from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import AccessToken
from .models import GameRoom, RoomMembership

User = get_user_model()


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
            else:
                await self.broadcast_room_state()
        else:
            await self.send_json({"type": "room.error", "message": "Unsupported room event."})

    async def room_state(self, event):
        await self.send_json({"type": "room.state", **event["payload"]})

    async def send_room_state(self):
        payload = await self.get_room_state()
        await self.send_json({"type": "room.state", **payload})

    async def broadcast_room_state(self):
        payload = await self.get_room_state()
        await self.channel_layer.group_send(
            self.group_name,
            {"type": "room_state", "payload": payload},
        )

    @database_sync_to_async
    def user_from_token(self, raw_token):
        token = AccessToken(raw_token)
        return User.objects.get(pk=token["user_id"], is_active=True)

    @database_sync_to_async
    def is_room_member(self):
        return RoomMembership.objects.filter(room__code=self.code, user=self.user).exists()

    @database_sync_to_async
    def update_ready(self, ready):
        RoomMembership.objects.filter(room__code=self.code, user=self.user).update(is_ready=ready)

    @database_sync_to_async
    def get_room_state(self):
        room = GameRoom.objects.get(code=self.code)
        memberships = list(room.memberships.select_related("user").order_by("joined_at"))
        return {
            "code": room.code,
            "status": room.status,
            "max_players": room.max_players,
            "host_username": room.host.username,
            "players": [membership.user.username for membership in memberships],
            "ready_players": [membership.user.username for membership in memberships if membership.is_ready],
            "player_count": len(memberships),
        }

    @database_sync_to_async
    def start_room(self):
        from django.db import transaction

        with transaction.atomic():
            room = GameRoom.objects.select_for_update().get(code=self.code)
            if room.host_id != self.user.id:
                return "Only the room host can start the match."
            if room.status != GameRoom.Status.WAITING:
                return "This room has already started."
            memberships = list(RoomMembership.objects.select_for_update().filter(room=room))
            if len(memberships) < 2:
                return "At least two players are required to start."
            if any(not membership.is_ready for membership in memberships):
                return "Every player must be ready before the host starts."
            room.status = GameRoom.Status.PLAYING
            room.save(update_fields=("status",))
        return None
