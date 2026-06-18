from channels.generic.websocket import AsyncWebsocketConsumer
import json


class TrackingConsumer(AsyncWebsocketConsumer):

    async def connect(self):

        self.awb = self.scope['url_route']['kwargs']['awb']

        self.group_name = f"tracking_{self.awb}"

        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):

        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )

    async def tracking_update(self, event):

        await self.send(
            text_data=json.dumps(
                event['data']
            )
        )