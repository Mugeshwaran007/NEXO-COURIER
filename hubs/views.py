from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Hub
from .models import ParcelMovement
from shipments.models import Parcel
from tracking.services import log_scan_event
from django.shortcuts import redirect
from accounts.models import DeliveryAgentProfile
from delivery.models import DeliveryAssignment
from .models import PickupAssignment
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.contrib import messages
from django.core.mail import EmailMessage
from django.template.loader import render_to_string


@login_required
def send_to_transit(
    request,
    assignment_id
):

    assignment = get_object_or_404(
        PickupAssignment,
        id=assignment_id
    )

    log_scan_event(
        assignment.parcel,
        "IN_TRANSIT",
        "Transit Vehicle",
        "Parcel moving to hub"
    )

    return redirect(
        f"/hub/pickup/{assignment.id}/"
    )


@login_required
def arrive_at_hub(
    request,
    assignment_id
):

    assignment = get_object_or_404(
        PickupAssignment,
        id=assignment_id
    )

    log_scan_event(
        assignment.parcel,
        "AT_HUB",
        "Main Hub",
        "Parcel reached hub"
    )

    agent = DeliveryAgentProfile.objects.filter(
        is_available=True
    ).first()

    if agent:

        DeliveryAssignment.objects.create(
            parcel=assignment.parcel,
            agent=agent
        )

    from shipments.models import Waybill

    waybill = Waybill.objects.filter(
        parcel=assignment.parcel
    ).first()

    email_body = render_to_string(
        "emails/at_hub.txt",
        {
            "customer_name":
                assignment.parcel.sender.user.username,

            "awb":
                assignment.parcel.awb_number,
        }
    )

    email = EmailMessage(
        subject=(
            f"NEXO Express | Shipment Reached Hub | "
            f"{assignment.parcel.awb_number}"
        ),
        body=email_body,
        from_email=(
            "NEXO Express "
            "<mugeshwaran418@gmail.com>"
        ),
        to=[
            assignment.parcel.sender.user.email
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

    return redirect(
        "/hub/dashboard/"
    )


@login_required
def verify_pickup_otp(
    request,
    assignment_id
):

    assignment = get_object_or_404(
        PickupAssignment,
        id=assignment_id,
        staff__user=request.user
    )

    if request.method == "POST":

        entered_otp = request.POST.get(
            "otp"
        )

        if assignment.verify_pickup_otp(
            entered_otp
        ):

            log_scan_event(
                assignment.parcel,
                "PICKED_UP",
                "Customer Location",
                "Pickup OTP Verified"
            )

            messages.success(
                request,
                "Pickup Verified"
            )

        else:

            messages.error(
                request,
                "Invalid OTP"
            )

    return redirect(
        f"/hub/pickup/{assignment.id}/"
    )


@login_required
def collect_parcel(
    request,
    assignment_id
):

    assignment = get_object_or_404(
        PickupAssignment,
        id=assignment_id
    )

    if assignment.otp_verified:

        assignment.is_completed = True

        assignment.completed_at = timezone.now()

        assignment.save()

    return redirect(
        f"/hub/pickup/{assignment.id}/"
    )


@login_required
def pickup_detail(
    request,
    assignment_id
):

    assignment = get_object_or_404(
        PickupAssignment,
        id=assignment_id,
        staff__user=request.user
    )

    return render(
        request,
        "pickup_detail.html",
        {
            "assignment": assignment
        }
    )


@login_required
def process_parcel(
    request
):

    parcels = Parcel.objects.all()

    if request.method == "POST":

        awb = request.POST.get(
            "parcel"
        )

        status = request.POST.get(
            "status"
        )

        parcel = Parcel.objects.get(
            awb_number=awb
        )

        log_scan_event(
            parcel,
            status,
            "Hub Processing",
            "Updated by staff"
        )

        return redirect(
            "/hub/process/"
        )

    return render(
        request,
        "hub_process.html",
        {
            "parcels": parcels
        }
    )


@login_required
def hub_manifest(
    request
):

    movements = ParcelMovement.objects.all().order_by(
        "-arrived_at"
    )

    return render(
        request,
        "hub_manifest.html",
        {
            "movements": movements
        }
    )


@login_required
def hub_dashboard(
    request
):

    assignments = PickupAssignment.objects.filter(
        staff__user=request.user
    )

    return render(
        request,
        "hub_dashboard.html",
        {
            "assignments": assignments
        }
    )


@login_required
def assign_agent(
    request
):

    parcels = Parcel.objects.filter(
        status="AT_HUB"
    )

    agents = DeliveryAgentProfile.objects.all()

    if request.method == "POST":

        parcel_id = request.POST.get(
            "parcel"
        )

        agent_id = request.POST.get(
            "agent"
        )

        parcel = Parcel.objects.get(
            id=parcel_id
        )

        agent = DeliveryAgentProfile.objects.get(
            id=agent_id
        )

        DeliveryAssignment.objects.create(
            parcel=parcel,
            agent=agent
        )

        return redirect(
            "/hub/assign-agent/"
        )

    return render(
        request,
        "assign_agent.html",
        {
            "parcels": parcels,
            "agents": agents
        }
    )