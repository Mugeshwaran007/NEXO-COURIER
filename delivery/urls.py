from django.urls import path

from .views import agent_dashboard ,agent_history, out_for_delivery, verify_agent_otp,deliver_parcel,failed_delivery
from .views import fail_delivery
urlpatterns = [

    path(
        "agent/dashboard/",
        agent_dashboard,
        name="agent_dashboard"
    ),
    path(
        'agent/history/',
        agent_history,
        name='agent_history'
    ),
    path(
        "agent/out-for-delivery/<int:assignment_id>/",
        out_for_delivery,
        name="out_for_delivery"
    ),
    path(
        "agent/deliver/<int:assignment_id>/",
        deliver_parcel,
        name="deliver_parcel"
    ),
    path(
        "agent/fail/<int:assignment_id>/",
        failed_delivery,
        name="failed_delivery"
    ),
    path(
        "agent/verify-otp/<int:assignment_id>/",
        verify_agent_otp,
        name="verify_agent_otp"
    ),
    path(
        "agent/fail/<int:assignment_id>/",
        fail_delivery,
        name="fail_delivery"
    ),

]