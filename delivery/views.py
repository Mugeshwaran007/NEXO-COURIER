from urllib import request

from django.shortcuts import render
from .models import DeliveryAssignment
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from tracking.services import log_scan_event
from .models import DeliveryAssignment
from django.contrib import messages
from django.core.mail import send_mail
from django.template.loader import render_to_string
@login_required
def failed_delivery(
    request,
    assignment_id
):

    assignment = get_object_or_404(
        DeliveryAssignment,
        id=assignment_id,
        agent__user=request.user
    )

    if request.method == "POST":

        reason = request.POST.get(
            "reason"
        )

        assignment.mark_failed(
            reason
        )

        send_mail(
            subject=(
                f"NEXO Express | Delivery Failed | "
                f"{assignment.parcel.awb_number}"
            ),
            message=(
                f"Dear Customer,\n\n"
                f"We attempted delivery but could not "
                f"complete it.\n\n"
                f"Reason:\n{reason}\n\n"
                f"Our team will contact you for "
                f"re-delivery."
            ),
            from_email=(
                "NEXO Express "
                "<mugeshwaran418@gmail.com>"
            ),
            recipient_list=[
                assignment.parcel.receiver_email
            ],
            fail_silently=False
        )

        return redirect(
            "/agent/dashboard/"
        )

    return render(
        request,
        "failed_delivery.html",
        {
            "assignment": assignment
        }
    )
@login_required
def deliver_parcel(
    request,
    assignment_id
):

    assignment = get_object_or_404(
        DeliveryAssignment,
        id=assignment_id,
        agent__user=request.user
    )

    if request.method == "POST":
        delivery_photo = request.FILES.get(
            "delivery_photo"
        )

        signature = request.FILES.get(
            "customer_signature"
        )

        otp = request.POST.get(
            "otp"
        )

        photo = request.FILES.get(
            "delivery_photo"
        )

        signature = request.FILES.get(
            "customer_signature"
        )

        if assignment.verify_delivery(
            otp
        ):
            if photo:

                assignment.delivery_photo = photo

            if signature:

                assignment.customer_signature = signature

            assignment.save()

            log_scan_event(
                assignment.parcel,
                "DELIVERED",
                "Customer Address",
                "Delivered Successfully"
            )

            messages.success(
                request,
                "Parcel Delivered"
            )
            send_mail(
                subject="Parcel Delivered Successfully",
                message=(
                    f"Courier Tracking System\n\n"

                    f"AWB Number: "
                    f"{assignment.parcel.awb_number}\n\n"

                    f"Status: DELIVERED\n\n"

                    f"Your parcel has been delivered successfully."
                ),
                from_email=(
                    "NEXO Express "
                    "<mugeshwaran418@gmail.com>"
                ),
                recipient_list=[
                    assignment.parcel.receiver_email
                ],
                fail_silently=False
            )

        else:

            messages.error(
                request,
                "Invalid Delivery OTP"
            )

    return redirect(
        "/agent/dashboard/"
    )
@login_required
def fail_delivery(
    request,
    assignment_id
):

    assignment = get_object_or_404(
        DeliveryAssignment,
        id=assignment_id,
        agent__user=request.user
    )

    if request.method == "POST":

        reason = request.POST.get(
            "reason"
        )

        assignment.mark_failed(
            reason
        )

        send_mail(
            subject=(
                f"NEXO Express | Delivery Attempt Failed | "
                f"{assignment.parcel.awb_number}"
            ),
            message=(
                f"Dear {assignment.parcel.receiver_name},\n\n"

                f"We attempted delivery but were unable "
                f"to complete it.\n\n"

                f"Reason:\n"
                f"{reason}\n\n"

                f"You may schedule a redelivery."
            ),
            from_email=(
                "NEXO Express "
                "<mugeshwaran418@gmail.com>"
            ),
            recipient_list=[
                assignment.parcel.receiver_email
            ],
            fail_silently=False
        )

        messages.error(
            request,
            "Delivery Marked Failed"
        )

    return redirect(
        "/agent/dashboard/"
    )
@login_required
def verify_agent_otp(
    request,
    assignment_id
):

    assignment = get_object_or_404(
        DeliveryAssignment,
        id=assignment_id,
        agent__user=request.user
    )

    if request.method == "POST":

        otp = request.POST.get(
            "otp"
        )

        if assignment.verify_agent_otp(
            otp
        ):

            messages.success(
                request,
                "Parcel Accepted"
            )

            messages.success(
                request,
                "Parcel Accepted"
            )

        else:

            messages.error(
                request,
                "Invalid OTP"
            )

    return redirect(
        "/agent/dashboard/"
    )

from django.core.mail import EmailMessage
from shipments.models import Waybill

@login_required
def out_for_delivery(
    request,
    assignment_id
):

    assignment = get_object_or_404(
        DeliveryAssignment,
        id=assignment_id
    )

    email_body = render_to_string(
        "emails/out_for_delivery.txt",
        {
            "receiver_name":
                assignment.parcel.receiver_name,

            "awb":
                assignment.parcel.awb_number,

            "delivery_otp":
                assignment.otp,
        }
    )

    waybill = Waybill.objects.filter(
        parcel=assignment.parcel
    ).first()

    email = EmailMessage(
        subject=(
            f"NEXO Express | Out For Delivery | "
            f"{assignment.parcel.awb_number}"
        ),
        body=email_body,
        from_email=(
            "NEXO Express "
            "<mugeshwaran418@gmail.com>"
        ),
        to=[
            assignment.parcel.receiver_email
        ]
    )

    if waybill:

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

    log_scan_event(
        assignment.parcel,
        "OUT_FOR_DELIVERY",
        "Delivery Route",
        "Parcel is out for delivery"
    )

    return redirect(
        "/agent/dashboard/"
    )
@login_required
def agent_history(request):

    assignments = DeliveryAssignment.objects.filter(
        agent__user=request.user
    )

    return render(
        request,
        'agent_history.html',
        {
            'assignments': assignments
        }
    )

@login_required
def agent_dashboard(request):

    assignments = DeliveryAssignment.objects.filter(
        agent__user=request.user
    )

    delivered = assignments.filter(
        is_delivered=True
    ).count()

    pending = assignments.filter(
        is_delivered=False
    ).count()

    return render(
        request,
        "agent_dashboard.html",
        {
            "assignments": assignments,
            "delivered": delivered,
            "pending": pending,
        }
    )