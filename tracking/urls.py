from django.urls import path
from .views import public_tracking
from .views import TrackParcelAPIView, public_tracking

urlpatterns = [
    path(
        'track/<str:awb>/',
        TrackParcelAPIView.as_view()
    ),
    path(
        'public-track/<str:awb>/',
        public_tracking,
        name='public_track'
    ),
]