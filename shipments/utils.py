import uuid


def generate_awb():
    return str(uuid.uuid4()).replace("-", "")[:12].upper()


PROGRESS_MAP = {
    'BOOKED': 15,
    'PICKUP_SCHEDULED': 30,
    'PICKED_UP': 45,
    'IN_TRANSIT': 60,
    'AT_HUB': 75,
    'OUT_FOR_DELIVERY': 90,
    'DELIVERED': 100,
    'FAILED_ATTEMPT': 90,
}


def get_progress_percent(status):
    """
    Returns a 0-100 progress percentage for a given
    Parcel/TrackingEvent status. Falls back to 0 for
    unrecognised statuses so the bar never looks fake.
    """

    return PROGRESS_MAP.get(status, 0)