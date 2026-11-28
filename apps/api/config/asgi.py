import os
from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django_asgi_app = get_asgi_application()

from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from django.urls import path
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from games.routing import websocket_urlpatterns


class LobbyConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        await self.accept()
        await self.send_json({"type": "connection.ready", "message": "Campus Wars realtime gateway ready"})

    async def receive_json(self, content, **kwargs):
        await self.send_json({"type": "message.received", "payload": content})


application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": AuthMiddlewareStack(URLRouter([
        path("ws/lobby/", LobbyConsumer.as_asgi()),
        *websocket_urlpatterns,
    ])),
})
