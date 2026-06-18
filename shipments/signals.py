from django.core.files import File
from io import BytesIO

import qrcode
import os

from django.conf import settings

from .pdf_utils import generate_waybill_pdf
from django.core.files.base import ContentFile
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Parcel, Waybill
from barcode import Code128
from barcode.writer import ImageWriter
from tracking.models import TrackingEvent

@receiver(post_save, sender=Parcel)
def create_waybill(sender, instance, created, **kwargs):

    if created:

        waybill = Waybill.objects.create(
            parcel=instance
        )

        qr = qrcode.make(instance.awb_number)

        buffer = BytesIO()

        qr.save(buffer, format="PNG")

        filename = f"{instance.awb_number}.png"

        waybill.qr_code.save(
            filename,
            ContentFile(buffer.getvalue()),
            save=True
        )

        barcode_buffer = BytesIO()

        code128 = Code128(
            instance.awb_number,
            writer=ImageWriter()
        )

        code128.write(barcode_buffer)

        barcode_filename = f"{instance.awb_number}.png"

        waybill.barcode_image.save(
            barcode_filename,
            ContentFile(barcode_buffer.getvalue()),
            save=True
        )
        pdf_dir = os.path.join(
            settings.MEDIA_ROOT,
            "waybills"
        )

        os.makedirs(pdf_dir, exist_ok=True)

        pdf_path = os.path.join(
            pdf_dir,
            f"{instance.awb_number}.pdf"
        )

        generate_waybill_pdf(
            instance,
            pdf_path
        )
        with open(pdf_path, "rb") as pdf:

            waybill.pdf_file.save(
                f"{instance.awb_number}.pdf",
                File(pdf),
                save=True
            )
        from tracking.services import log_scan_event
        log_scan_event(
            instance,
            'PICKUP_SCHEDULED',
            'Chennai',
            'Pickup scheduled automatically'
        )