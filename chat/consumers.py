import json
from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import sync_to_async
from .models import Thread, Message

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.thread_id = self.scope['url_route']['kwargs']['thread_id']
        self.room_group_name = f"chat_{self.thread_id}"
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        if data["action"] == "send_message":
            user = self.scope["user"]
            message_type = data.get("message_type", "text")
            content = data.get("content", "")

            msg = await sync_to_async(Message.objects.create)(
                thread_id=self.thread_id,
                user=user,
                content=content if message_type == "text" else "",
                file=None,  # you can update for file uploads later
                message_type=message_type
            )

            # ✅ Broadcast to everyone in the room, including sender
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    "type": "chat_message",
                    "id": msg.id,
                    "user_id": user.id,
                    "content": msg.content,
                    "timestamp": msg.timestamp.strftime("%H:%M"),
                    "message_type": msg.message_type
                }
            )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            "event": "new_message",
            "message": {
                "id": event["id"],
                "content": event["content"],
                "timestamp": event["timestamp"],
                "is_me": self.scope["user"].id == event["user_id"],
                "message_type": event["message_type"]
            }
        }))
