import os

from channels.routing import ProtocolTypeRouter
from channels.routing import URLRouter

from django.core.asgi import get_asgi_application

from tracking.routing import websocket_urlpatterns

os.environ.setdefault(
    'DJANGO_SETTINGS_MODULE',
    'cpts.settings'
)

application = ProtocolTypeRouter({

    "http": get_asgi_application(),

    "websocket": URLRouter(
        websocket_urlpatterns
    ),
})