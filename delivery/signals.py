from django.db.models.signals import post_save
from django.dispatch import receiver

from tracking.models import TrackingEvent
from .models import DeliveryAssignment


@receiver(post_save, sender=DeliveryAssignment)
def create_delivery_tracking(sender, instance, created, **kwargs):

    if created:

        TrackingEvent.objects.create(
            parcel=instance.parcel,
            status='OUT_FOR_DELIVERY',
            location='Delivery Route',
            remarks='Parcel assigned to delivery agent'
        )