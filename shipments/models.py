from django.db import models
from accounts.models import CustomerProfile
from .utils import generate_awb
from .pricing import calculate_price
import os
import qrcode
import barcode

from io import BytesIO

from django.core.files import File
from django.core.files.base import ContentFile

from barcode.writer import ImageWriter


class Parcel(models.Model):

    SERVICE_CHOICES = (
        ('STANDARD', 'Standard'),
        ('EXPRESS', 'Express'),
        ('OVERNIGHT', 'Overnight'),
    )

    STATUS_CHOICES = (
        ('BOOKED', 'Booked'),
        ('PICKUP_SCHEDULED', 'Pickup Scheduled'),
        ('PICKED_UP', 'Picked Up'),
        ('IN_TRANSIT', 'In Transit'),
        ('AT_HUB', 'At Hub'),
        ('OUT_FOR_DELIVERY', 'Out for Delivery'),
        ('DELIVERED', 'Delivered'),
        ('FAILED_ATTEMPT', 'Delivery Attempt Failed'),
    )

    awb_number = models.CharField(
        max_length=12,
        unique=True,
        default=generate_awb
    )

    sender = models.ForeignKey(
        CustomerProfile,
        on_delete=models.PROTECT
    )

    receiver_name = models.CharField(
        max_length=200
    )

    receiver_phone = models.CharField(
        max_length=15
    )
    receiver_email = models.EmailField()

    receiver_address = models.TextField()

    receiver_pincode = models.CharField(
        max_length=10
    )

    weight_kg = models.DecimalField(
        max_digits=6,
        decimal_places=2
    )

    service_type = models.CharField(
        max_length=20,
        choices=SERVICE_CHOICES,
        default='STANDARD'
    )
    parcel_image = models.ImageField(
        upload_to='parcel_images/',
        blank=True,
        null=True
    )

    pickup_date = models.DateField(
        null=True,
        blank=True
    )

    pickup_time = models.TimeField(
        null=True,
        blank=True
    )

    pickup_location = models.TextField(
        blank=True
    )
    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default='BOOKED'
    )

    charge = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0
    )

    booked_at = models.DateTimeField(
        auto_now_add=True
    )
    def save(self, *args, **kwargs):

        self.charge = calculate_price(
            self.weight_kg,
            self.service_type
        )

        super().save(*args, **kwargs)
    def __str__(self):
        return self.awb_number
class Waybill(models.Model):

    parcel = models.OneToOneField(
        Parcel,
        on_delete=models.CASCADE
    )

    barcode_image = models.ImageField(
        upload_to='barcodes/',
        blank=True,
        null=True
    )

    qr_code = models.ImageField(
        upload_to='qrcodes/',
        blank=True,
        null=True
    )

    pdf_file = models.FileField(
        upload_to='waybills/',
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )