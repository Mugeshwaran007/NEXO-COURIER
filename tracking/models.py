from django.db import models

from shipments.models import Parcel


class TrackingEvent(models.Model):

    STATUS_CHOICES = (
        ('BOOKED', 'Booked'),
        ('PICKUP_SCHEDULED', 'Pickup Scheduled'),
        ('PICKED_UP', 'Picked Up'),
        ('IN_TRANSIT', 'In Transit'),
        ('AT_HUB', 'At Hub'),
        ('OUT_FOR_DELIVERY', 'Out For Delivery'),
        ('DELIVERED', 'Delivered'),
        ('FAILED_ATTEMPT', 'Failed Attempt'),
    )

    parcel = models.ForeignKey(
        Parcel,
        on_delete=models.CASCADE,
        related_name='tracking_events'
    )

    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES
    )

    location = models.CharField(
        max_length=200
    )

    remarks = models.TextField(
        blank=True
    )

    timestamp = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.parcel.awb_number} - {self.status}"