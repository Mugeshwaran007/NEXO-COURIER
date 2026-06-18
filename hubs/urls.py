from django.urls import path

from .views import arrive_at_hub, hub_dashboard ,hub_manifest ,process_parcel,assign_agent,pickup_detail,collect_parcel,verify_pickup_otp
from .views import send_to_transit,arrive_at_hub
urlpatterns = [

    path(
        'hub/dashboard/',
        hub_dashboard,
        name='hub_dashboard'
    ),
    path(
        'hub/manifest/',
        hub_manifest,
        name='hub_manifest'
    ),
    path(
        'hub/process/',
        process_parcel,
        name='process_parcel'
    ),
    path(
        'hub/assign-agent/',
        assign_agent,
        name='assign_agent'
    ),
    path(
        'hub/pickup/<int:assignment_id>/',
        pickup_detail,
        name='pickup_detail'
    ),
    path(
        'hub/collect/<int:assignment_id>/',
        collect_parcel,
        name='collect_parcel'
    ),
    path(
        'hub/pickup/<int:assignment_id>/verify/',
        verify_pickup_otp,
        name='verify_pickup_otp'
    ),
    path(
        'hub/transit/<int:assignment_id>/',
        send_to_transit,
        name='send_to_transit'
    ),

    path(
        'hub/at-hub/<int:assignment_id>/',
        arrive_at_hub,
        name='arrive_at_hub'
    ),


]