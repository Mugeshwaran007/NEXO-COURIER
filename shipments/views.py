from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import ParcelBookingForm
from .models import Parcel, Waybill
from .utils import get_progress_percent
from tracking.models import TrackingEvent
from accounts.models import StaffProfile
from hubs.models import PickupAssignment
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from delivery.models import DeliveryAssignment
@login_required
def waybill_detail(request, awb):
    parcel = get_object_or_404(
        Parcel,
        awb_number=awb,
        sender__user=request.user
    )

    waybill = Waybill.objects.filter(
        parcel=parcel
    ).first()

    return render(
        request,
        'shipments/waybill_detail.html',
        {
            'parcel': parcel,
            'waybill': waybill
        }
    )


@login_required
def shipment_detail(request, awb):
    parcel = get_object_or_404(
        Parcel,
        awb_number=awb,
        sender__user=request.user
    )

    events = TrackingEvent.objects.filter(
        parcel=parcel
    ).order_by('-timestamp')

    progress_percent = get_progress_percent(parcel.status)

    return render(
        request,
        'shipments/shipment_detail.html',
        {
            'parcel': parcel,
            'events': events,
            'progress_percent': progress_percent,
        }
    )


@login_required
def redelivery(request, awb):

    parcel = get_object_or_404(
        Parcel,
        awb_number=awb,
        sender__user=request.user
    )

    delivery = DeliveryAssignment.objects.filter(
        parcel=parcel
    ).first()

    if request.method == "POST":

        if delivery:

            delivery.schedule_redelivery()

            from django.core.mail import send_mail

            send_mail(
                subject=(
                    f"NEXO Express | Redelivery Scheduled | "
                    f"{parcel.awb_number}"
                ),
                message=(
                    f"Dear {parcel.receiver_name},\n\n"

                    f"Your redelivery request has been accepted.\n\n"

                    f"AWB Number: {parcel.awb_number}\n\n"

                    f"A delivery executive will attempt delivery again."
                ),
                from_email=(
                    "NEXO Express "
                    "<mugeshwaran418@gmail.com>"
                ),
                recipient_list=[
                    parcel.receiver_email
                ],
                fail_silently=False
            )

        return redirect(
            f"/shipments/{awb}/"
        )

    return render(
        request,
        "shipments/redelivery.html",
        {
            "parcel": parcel
        }
    )
@login_required
def my_shipments(request):
    parcels = Parcel.objects.filter(
        sender__user=request.user
    ).order_by('-booked_at')

    for parcel in parcels:
        parcel.progress_percent = get_progress_percent(parcel.status)

    return render(
        request,
        'shipments/my_shipments.html',
        {
            'parcels': parcels
        }
    )


def booking_success(request, awb):
    parcel = get_object_or_404(
        Parcel,
        awb_number=awb,
        sender__user=request.user
    )

    return render(
        request,
        "booking_success.html",
        {
            "parcel": parcel
        }
    )


@login_required
def book_parcel(request):
    if request.method == "POST":
        form = ParcelBookingForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            parcel = form.save(
                commit=False
            )

            parcel.sender = (
                request.user.customerprofile
            )

            parcel.save()
            staff_members = StaffProfile.objects.all()

            if staff_members.exists():

                staff = staff_members.order_by(
                    "current_workload"
                ).first()
                staff.current_workload += 1
                staff.save()

                assignment = PickupAssignment.objects.create(
                    parcel=parcel,
                    staff=staff
                )
                email_body = render_to_string(
                    "emails/booking_confirmation.txt",
                    {
                        "customer_name":
                            request.user.username,

                        "awb":
                            parcel.awb_number,

                        "receiver":
                            parcel.receiver_name,

                        "service":
                            parcel.service_type,

                        "weight":
                            parcel.weight_kg,

                        "pickup_date":
                            parcel.pickup_date,

                        "pickup_time":
                            parcel.pickup_time,

                        "pickup_otp":
                            assignment.pickup_otp,
                    }
                )

                waybill = Waybill.objects.get(
                    parcel=parcel
                )

                email = EmailMessage(
                    subject=(
                        f"NEXO Express | Shipment Booked | "
                        f"{parcel.awb_number}"
                    ),
                    body=email_body,
                    from_email=(
                        "NEXO Express "
                        "<mugeshwaran418@gmail.com>"
                    ),
                    to=[
                        request.user.email
                    ]
                )

                if waybill.pdf_file:
                    email.attach_file(
                        waybill.pdf_file.path
                    )

                if waybill.qr_code:
                    email.attach_file(
                        waybill.qr_code.path
                    )

                if waybill.barcode_image:
                    email.attach_file(
                        waybill.barcode_image.path
                    )

                email.send()
            return redirect(
                f"/booking-success/{parcel.awb_number}/"
            )

    else:
        form = ParcelBookingForm()

    return render(
        request,
        "book_parcel.html",
        {
            "form": form
        }
    )