from django.db import models
from shipments.models import Parcel
from accounts.models import DeliveryAgentProfile
import random
from django.utils import timezone
from tracking.models import TrackingEvent
from tracking.services import log_scan_event
from accounts.models import DeliveryAgentProfile

def generate_otp():
    return str(
        random.randint(
            100000,
            999999
        )
    )


class DeliveryAssignment(models.Model):
    customer_signature = models.ImageField(
        upload_to='customer_signatures/',
        blank=True,
        null=True
    )

    failure_reason = models.TextField(
        blank=True
    )

    delivery_photo = models.ImageField(
        upload_to='delivery_photos/',
        blank=True,
        null=True
    )

    redelivery_required = models.BooleanField(
        default=False
    )

    parcel = models.OneToOneField(
        Parcel,
        on_delete=models.CASCADE
    )

    agent = models.ForeignKey(
        DeliveryAgentProfile,
        on_delete=models.CASCADE
    )

    otp = models.CharField(
        max_length=6,
        default=generate_otp
    )
    assigned_at = models.DateTimeField(
        auto_now_add=True
    )

    is_delivered = models.BooleanField(
        default=False
    )

    delivered_at = models.DateTimeField(
        blank=True,
        null=True
    )

    def __str__(self):
        return self.parcel.awb_number

    def verify_delivery(
        self,
        entered_otp
    ):

        if entered_otp == self.otp:

            self.is_delivered = True

            self.delivered_at = timezone.now()

            self.save()

            TrackingEvent.objects.create(
                parcel=self.parcel,
                status='DELIVERED',
                location='Customer Address',
                remarks='Parcel delivered successfully'
            )

            return True

        return False

    def mark_failed(
        self,
        reason
    ):

        self.failure_reason = reason

        self.redelivery_required = True

        self.save()

        log_scan_event(
            self.parcel,
            "FAILED_ATTEMPT",
            "Customer Address",
            reason
        )

    def schedule_redelivery(self):

        self.redelivery_required = False

        self.is_delivered = False

        self.failure_reason = ""

        self.otp = generate_otp()

        self.save()

        log_scan_event(
            self.parcel,
            "OUT_FOR_DELIVERY",
            "Delivery Route",
            "Re-delivery scheduled"
        )