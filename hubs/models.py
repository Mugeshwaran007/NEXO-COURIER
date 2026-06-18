from django.db import models
import random
from django.utils import timezone

from shipments.models import Parcel
from tracking.models import TrackingEvent
from tracking.services import log_scan_event
from accounts.models import StaffProfile


class Hub(models.Model):

    name = models.CharField(
        max_length=100
    )

    city = models.CharField(
        max_length=100
    )

    address = models.TextField()

    def __str__(self):
        return self.name


class ParcelMovement(models.Model):

    parcel = models.ForeignKey(
        Parcel,
        on_delete=models.CASCADE
    )

    hub = models.ForeignKey(
        Hub,
        on_delete=models.CASCADE
    )

    arrived_at = models.DateTimeField(
        auto_now_add=True
    )

    departed_at = models.DateTimeField(
        blank=True,
        null=True
    )

    remarks = models.TextField(
        blank=True
    )

    def __str__(self):
        return f"{self.parcel.awb_number} - {self.hub.name}"

    def mark_departed(self):

        self.save()

        log_scan_event(
            self.parcel,
            'OUT_FOR_DELIVERY',
            self.hub.city,
            f'Parcel departed from {self.hub.name}'
        )

    def save(self, *args, **kwargs):

        is_new = self.pk is None

        super().save(*args, **kwargs)

        if is_new and self.parcel.status != 'AT_HUB':

            log_scan_event(
                self.parcel,
                'AT_HUB',
                self.hub.city,
                f'Parcel arrived at {self.hub.name}'
            )


def generate_pickup_otp():

    return str(
        random.randint(
            100000,
            999999
        )
    )


class PickupAssignment(models.Model):

    parcel = models.OneToOneField(
        Parcel,
        on_delete=models.CASCADE
    )

    staff = models.ForeignKey(
        StaffProfile,
        on_delete=models.CASCADE
    )

    pickup_otp = models.CharField(
        max_length=6,
        default=generate_pickup_otp
    )

    otp_verified = models.BooleanField(
        default=False
    )

    assigned_at = models.DateTimeField(
        auto_now_add=True
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    is_completed = models.BooleanField(
        default=False
    )

    def verify_pickup_otp(
        self,
        entered_otp
    ):

        if entered_otp == self.pickup_otp:

            self.otp_verified = True

            self.is_completed = True

            self.completed_at = timezone.now()

            self.save()

            return True

        return False

    def __str__(self):

        return (
            f"{self.parcel.awb_number}"
            f" -> "
            f"{self.staff.user.email}"
        )