from tracking.models import TrackingEvent
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from tracking.models import TrackingEvent
from .utils import validate_transition
def log_scan_event(
    parcel,
    new_status,
    location,
    remarks=""
):

    validate_transition(
        parcel.status,
        new_status
    )

    event = TrackingEvent.objects.create(
        parcel=parcel,
        status=new_status,
        location=location,
        remarks=remarks
    )

    parcel.status = new_status

    parcel.save(
        update_fields=["status"]
    )

    channel_layer = get_channel_layer()

    async_to_sync(
        channel_layer.group_send
    )(
        f"tracking_{parcel.awb_number}",
        {
            "type": "tracking_update",
            "data": {
                "awb": parcel.awb_number,
                "status": new_status,
                "location": location,
                "remarks": remarks
            }
        }
    )

    return event