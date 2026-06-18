from rest_framework.response import Response
from rest_framework.views import APIView

from shipments.models import Parcel
from shipments.utils import get_progress_percent

from .models import TrackingEvent
from .serializers import TrackingEventSerializer
from django.shortcuts import render
from delivery.models import DeliveryAssignment


def public_tracking(request, awb):

    parcel = Parcel.objects.get(
        awb_number=awb
    )

    events = parcel.tracking_events.all().order_by(
        '-timestamp'
    )

    delivery_partner = None

    assignment = DeliveryAssignment.objects.filter(
        parcel=parcel
    ).select_related('agent__user').first()

    if assignment:

        agent_user = assignment.agent.user

        delivery_partner = {
            "name": (
                f"{agent_user.first_name} {agent_user.last_name}".strip()
                or agent_user.email
            ),
            "vehicle": assignment.agent.get_vehicle_type_display(),
            "phone": agent_user.phone or "Not available",
        }

    return render(
        request,
        'tracking/track.html',
        {
            'parcel': parcel,
            'events': events,
            'delivery_partner': delivery_partner,
            'progress_percent': get_progress_percent(parcel.status),
        }
    )

class TrackParcelAPIView(APIView):

    def get(self, request, awb):

        parcel = Parcel.objects.get(
            awb_number=awb
        )

        events = TrackingEvent.objects.filter(
            parcel=parcel
        ).order_by('timestamp')

        serializer = TrackingEventSerializer(
            events,
            many=True
        )

        latest_status = events.last()

        return Response({

            "awb_number": parcel.awb_number,

            "receiver_name": parcel.receiver_name,

            "receiver_phone": parcel.receiver_phone,

            "service_type": parcel.service_type,

            "weight_kg": str(parcel.weight_kg),

            "charge": str(parcel.charge),

            "current_status":
                latest_status.status if latest_status else "UNKNOWN",

            "history": serializer.data
        })