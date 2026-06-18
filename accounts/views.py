from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.hashers import check_password
from django.core.mail import send_mail
from django.utils import timezone
from functools import wraps

from shipments.models import Parcel
from hubs.models import PickupAssignment
from delivery.models import DeliveryAssignment

from .forms import (
    RegisterForm,
    PickupOTPForm,
    StaffAgentCreationForm,
    ProfileEditForm,
    CustomerAddressForm,
    ComplaintForm,
    PasswordResetRequestForm,
    PasswordResetConfirmForm,
    PasswordChangeOTPForm,
    PasswordChangeConfirmForm,
)
from .models import (
    CustomerProfile,
    StaffProfile,
    DeliveryAgentProfile,
    EmailOTP,
    ComplaintMessage,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def admin_required(view_func):

    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):

        if not request.user.is_authenticated or request.user.role != "ADMIN":

            messages.error(
                request,
                "You do not have permission to access this page."
            )

            return redirect("/")

        return view_func(request, *args, **kwargs)

    return _wrapped


SUPPORT_EMAIL = "mugeshwaran418@gmail.com"
SUPPORT_PHONE = "6374173440"
SUPPORT_NAME = "Mugeshwaran"


# ---------------------------------------------------------------------------
# Contact page
# ---------------------------------------------------------------------------

def contact_page(request):

    awb = request.GET.get("awb", "")

    if request.method == "POST":

        form = ComplaintForm(request.POST)

        if form.is_valid():

            complaint = form.save(commit=False)

            if request.user.is_authenticated:
                complaint.submitted_by = request.user

            complaint.save()

            recipient_email = SUPPORT_EMAIL
            recipient_name = SUPPORT_NAME

            if complaint.awb_number:

                parcel = Parcel.objects.filter(
                    awb_number=complaint.awb_number
                ).first()

                if parcel:

                    pickup = PickupAssignment.objects.filter(
                        parcel=parcel
                    ).select_related("staff__user").first()

                    delivery = DeliveryAssignment.objects.filter(
                        parcel=parcel
                    ).select_related("agent__user").first()

                    if delivery and delivery.agent.user.email:

                        recipient_email = delivery.agent.user.email
                        recipient_name = (
                            f"{delivery.agent.user.first_name} "
                            f"{delivery.agent.user.last_name}"
                        ).strip() or delivery.agent.user.email

                    elif pickup and pickup.staff.user.email:

                        recipient_email = pickup.staff.user.email
                        recipient_name = (
                            f"{pickup.staff.user.first_name} "
                            f"{pickup.staff.user.last_name}"
                        ).strip() or pickup.staff.user.email

            try:

                send_mail(
                    subject=(
                        f"NEXO Express | New Complaint from {complaint.name}"
                        + (
                            f" | AWB {complaint.awb_number}"
                            if complaint.awb_number else ""
                        )
                    ),
                    message=(
                        f"Hello {recipient_name},\n\n"
                        f"A new message has been submitted via the Contact "
                        f"Us page.\n\n"
                        f"Name: {complaint.name}\n"
                        f"Email: {complaint.email}\n"
                        f"Phone: {complaint.phone}\n"
                        f"AWB Number: {complaint.awb_number or 'N/A'}\n"
                        f"Subject: {complaint.subject or 'N/A'}\n\n"
                        f"Message:\n{complaint.message}\n\n"
                        f"Please log in to the Admin Dashboard to view and "
                        f"respond to this complaint.\n\n"
                        f"Regards,\nNEXO Express System"
                    ),
                    from_email=f"NEXO Express <{SUPPORT_EMAIL}>",
                    recipient_list=[recipient_email],
                    fail_silently=True,
                )

            except Exception:
                pass

            messages.success(
                request,
                "Your message has been sent successfully. "
                "Our team will get back to you shortly."
            )

            return redirect("/contact/")

    else:

        initial = {"awb_number": awb}

        if request.user.is_authenticated:

            initial["name"] = (
                f"{request.user.first_name} {request.user.last_name}".strip()
            )

            initial["email"] = request.user.email
            initial["phone"] = request.user.phone

        form = ComplaintForm(initial=initial)

    return render(
        request,
        'contact.html',
        {
            "form": form,
            "support_email": SUPPORT_EMAIL,
            "support_phone": SUPPORT_PHONE,
            "support_name": SUPPORT_NAME,
        }
    )


# ---------------------------------------------------------------------------
# Forgot password (email OTP based)
# ---------------------------------------------------------------------------

def forgot_password(request):

    from .models import CustomUser

    step = request.POST.get("step", "request")

    if request.method == "POST" and step == "request":

        form = PasswordResetRequestForm(request.POST)

        if form.is_valid():

            email = form.cleaned_data["email"]

            user = CustomUser.objects.filter(email__iexact=email).first()

            if user:

                otp_obj = EmailOTP.objects.create(
                    user=user,
                    purpose="PASSWORD_RESET"
                )

                send_mail(
                    subject="NEXO Express | Password Reset OTP",
                    message=(
                        f"Hello {user.first_name or user.email},\n\n"
                        f"Your OTP to reset your NEXO Express password is: "
                        f"{otp_obj.otp}\n\n"
                        f"This OTP is valid for 10 minutes. If you did not "
                        f"request this, please ignore this email.\n\n"
                        f"Regards,\nNEXO Express Support"
                    ),
                    from_email=f"NEXO Express <{SUPPORT_EMAIL}>",
                    recipient_list=[user.email],
                    fail_silently=True,
                )

            messages.success(
                request,
                "If an account exists for that email, an OTP has been sent."
            )

            return render(
                request,
                "forgot_password.html",
                {
                    "step": "confirm",
                    "email": email,
                    "confirm_form": PasswordResetConfirmForm(
                        initial={"email": email}
                    ),
                }
            )

    elif request.method == "POST" and step == "confirm":

        confirm_form = PasswordResetConfirmForm(request.POST)

        if confirm_form.is_valid():

            email = confirm_form.cleaned_data["email"]
            otp = confirm_form.cleaned_data["otp"]
            new_password = confirm_form.cleaned_data["new_password1"]

            user = CustomUser.objects.filter(email__iexact=email).first()

            otp_obj = None

            if user:

                otp_obj = EmailOTP.objects.filter(
                    user=user,
                    purpose="PASSWORD_RESET",
                    otp=otp,
                    is_used=False
                ).order_by("-created_at").first()

            if not user or not otp_obj or otp_obj.is_expired():

                messages.error(
                    request,
                    "Invalid or expired OTP. Please request a new one."
                )

                return render(
                    request,
                    "forgot_password.html",
                    {
                        "step": "confirm",
                        "email": email,
                        "confirm_form": confirm_form,
                    }
                )

            user.set_password(new_password)
            user.save()

            otp_obj.is_used = True
            otp_obj.save()

            messages.success(
                request,
                "Your password has been reset successfully. "
                "You can now log in with your new password."
            )

            return redirect("/login/")

        return render(
            request,
            "forgot_password.html",
            {
                "step": "confirm",
                "email": request.POST.get("email", ""),
                "confirm_form": confirm_form,
            }
        )

    return render(
        request,
        'forgot_password.html',
        {
            "step": "request",
            "request_form": PasswordResetRequestForm(),
        }
    )


# ---------------------------------------------------------------------------
# Register / Login / Logout
# ---------------------------------------------------------------------------

def register_page(request):

    if request.method == "POST":

        form = RegisterForm(request.POST)

        if form.is_valid():

            user = form.save(commit=False)

            user.username = (
                form.cleaned_data["email"]
            )

            user.role = "CUSTOMER"

            user.set_password(
                form.cleaned_data["password1"]
            )

            user.save()

            CustomerProfile.objects.create(
                user=user
            )

            messages.success(
                request,
                "Account created successfully. Please log in."
            )

            return redirect("/login/")

    else:

        form = RegisterForm()

    return render(
        request,
        "register.html",
        {
            "form": form
        }
    )


def login_page(request):

    if request.method == "POST":

        email = request.POST.get("email")

        password = request.POST.get("password")

        user = authenticate(
            request,
            email=email,
            password=password
        )

        if user:

            login(
                request,
                user
            )

            if user.role == "CUSTOMER":

                return redirect(
                    "/customer/dashboard/"
                )

            elif user.role == "AGENT":

                return redirect(
                    "/agent/dashboard/"
                )

            elif user.role == "STAFF":

                return redirect(
                    "/hub/dashboard/"
                )

            elif user.role == "ADMIN":

                return redirect(
                    "/analytics/admin-ops/"
                )

        else:

            messages.error(
                request,
                "Invalid email or password."
            )

    return render(
        request,
        "login.html"
    )


def logout_page(request):

    logout(request)

    return redirect("/")


# ---------------------------------------------------------------------------
# Admin: create Staff / Agent accounts
# ---------------------------------------------------------------------------

@admin_required
def create_staff_agent(request):

    if request.method == "POST":

        form = StaffAgentCreationForm(request.POST)

        if form.is_valid():

            user = form.save(commit=False)

            user.username = form.cleaned_data["email"]
            user.role = form.cleaned_data["role"]
            user.set_password(form.cleaned_data["password1"])
            user.save()

            if user.role == "STAFF":

                StaffProfile.objects.create(
                    user=user,
                    employee_id=form.cleaned_data["employee_id"]
                )

            elif user.role == "AGENT":

                DeliveryAgentProfile.objects.create(
                    user=user,
                    vehicle_type=form.cleaned_data.get("vehicle_type") or "BIKE"
                )

            try:

                send_mail(
                    subject="NEXO Express | Your Account Has Been Created",
                    message=(
                        f"Hello {user.first_name or user.email},\n\n"
                        f"An account has been created for you on the NEXO "
                        f"Express Courier Tracking System.\n\n"
                        f"Role: {user.get_role_display()}\n"
                        f"Login Email: {user.email}\n\n"
                        f"Please use the password provided to you by the "
                        f"administrator to log in, and change it from your "
                        f"profile page after first login.\n\n"
                        f"Regards,\nNEXO Express Admin Team"
                    ),
                    from_email=f"NEXO Express <{SUPPORT_EMAIL}>",
                    recipient_list=[user.email],
                    fail_silently=True,
                )

            except Exception:
                pass

            messages.success(
                request,
                f"{user.get_role_display()} account created successfully "
                f"for {user.email}."
            )

            return redirect("/manage/create-account/")

    else:

        form = StaffAgentCreationForm()

    staff_list = StaffProfile.objects.select_related("user").all()
    agent_list = DeliveryAgentProfile.objects.select_related("user").all()

    return render(
        request,
        "admin_create_account.html",
        {
            "form": form,
            "staff_list": staff_list,
            "agent_list": agent_list,
        }
    )


@admin_required
def admin_complaints(request):

    complaints = ComplaintMessage.objects.all().order_by("-created_at")

    if request.method == "POST":

        complaint_id = request.POST.get("complaint_id")
        new_status = request.POST.get("status")

        complaint = get_object_or_404(ComplaintMessage, id=complaint_id)

        if new_status in dict(ComplaintMessage.STATUS_CHOICES):

            complaint.status = new_status
            complaint.save()

            messages.success(
                request,
                "Complaint status updated."
            )

        return redirect("/manage/complaints/")

    return render(
        request,
        "admin_complaints.html",
        {
            "complaints": complaints,
        }
    )


# ---------------------------------------------------------------------------
# Profile page
# ---------------------------------------------------------------------------

@login_required
def customer_profile(request):

    profile = None
    address_form = None

    if request.user.role == "CUSTOMER":

        profile, _ = CustomerProfile.objects.get_or_create(
            user=request.user
        )

    if request.method == "POST" and request.POST.get("form_type") == "personal_details":

        edit_form = ProfileEditForm(
            request.POST,
            request.FILES,
            instance=request.user
        )

        if edit_form.is_valid():

            edit_form.save()

            if profile is not None:

                address_form = CustomerAddressForm(
                    request.POST,
                    instance=profile
                )

                if address_form.is_valid():
                    address_form.save()

            messages.success(
                request,
                "Your profile has been updated successfully."
            )

            return redirect("/profile/")

    else:

        edit_form = ProfileEditForm(instance=request.user)

        if profile is not None:
            address_form = CustomerAddressForm(instance=profile)

    member_since = request.user.created_at
    membership_days = (timezone.now() - member_since).days

    if membership_days >= 365:
        membership_tier = "Gold Member"
    elif membership_days >= 90:
        membership_tier = "Silver Member"
    else:
        membership_tier = "New Member"

    password_change_otp_form = PasswordChangeOTPForm()
    password_change_confirm_form = PasswordChangeConfirmForm()

    return render(
        request,
        'profile.html',
        {
            'profile': profile,
            'edit_form': edit_form,
            'address_form': address_form,
            'member_since': member_since,
            'membership_days': membership_days,
            'membership_tier': membership_tier,
            'password_change_otp_form': password_change_otp_form,
            'password_change_confirm_form': password_change_confirm_form,
        }
    )


@login_required
def request_password_change_otp(request):

    if request.method == "POST":

        form = PasswordChangeOTPForm(request.POST)

        if form.is_valid():

            current_password = form.cleaned_data["current_password"]

            if not check_password(current_password, request.user.password):

                messages.error(
                    request,
                    "Your current password is incorrect."
                )

                return redirect("/profile/")

            otp_obj = EmailOTP.objects.create(
                user=request.user,
                purpose="PASSWORD_CHANGE"
            )

            send_mail(
                subject="NEXO Express | Password Change OTP",
                message=(
                    f"Hello {request.user.first_name or request.user.email},\n\n"
                    f"Your OTP to confirm your password change is: "
                    f"{otp_obj.otp}\n\n"
                    f"This OTP is valid for 10 minutes. If you did not "
                    f"request this, please secure your account immediately.\n\n"
                    f"Regards,\nNEXO Express Support"
                ),
                from_email=f"NEXO Express <{SUPPORT_EMAIL}>",
                recipient_list=[request.user.email],
                fail_silently=True,
            )

            messages.success(
                request,
                f"An OTP has been sent to {request.user.email}. "
                f"Enter it below to confirm your new password."
            )

        else:

            messages.error(
                request,
                "Please enter your current password."
            )

    return redirect("/profile/")


@login_required
def confirm_password_change(request):

    if request.method == "POST":

        form = PasswordChangeConfirmForm(request.POST)

        if form.is_valid():

            otp = form.cleaned_data["otp"]
            new_password = form.cleaned_data["new_password1"]

            otp_obj = EmailOTP.objects.filter(
                user=request.user,
                purpose="PASSWORD_CHANGE",
                otp=otp,
                is_used=False
            ).order_by("-created_at").first()

            if not otp_obj or otp_obj.is_expired():

                messages.error(
                    request,
                    "Invalid or expired OTP. Please request a new one."
                )

                return redirect("/profile/")

            request.user.set_password(new_password)
            request.user.save()

            otp_obj.is_used = True
            otp_obj.save()

            messages.success(
                request,
                "Your password has been changed successfully. "
                "Please use it the next time you log in."
            )

        else:

            messages.error(
                request,
                "Please correct the errors below and try again."
            )

    return redirect("/profile/")


# ---------------------------------------------------------------------------
# Customer dashboard
# ---------------------------------------------------------------------------

@login_required
def customer_dashboard(request):

    parcels = Parcel.objects.filter(
        sender__user=request.user
    ).order_by('-booked_at')

    total_shipments = parcels.count()

    delivered = parcels.filter(
        status='DELIVERED'
    ).count()

    pending = parcels.exclude(
        status='DELIVERED'
    ).count()

    return render(
        request,
        'customer_dashboard.html',
        {
            'total_shipments': total_shipments,
            'delivered': delivered,
            'pending': pending,
            'parcels': parcels,
        }
    )


# ---------------------------------------------------------------------------
# Pickup OTP verification
# ---------------------------------------------------------------------------

@login_required
def verify_pickup_otp(request, awb):

    assignment = PickupAssignment.objects.get(
        parcel__awb_number=awb,
        parcel__sender__user=request.user
    )

    message = ""

    if request.method == "POST":

        otp = request.POST.get("otp")

        if otp == assignment.pickup_otp:

            assignment.otp_verified = True
            assignment.save()

            message = "Pickup Verified Successfully"

        else:

            message = "Invalid OTP"

    return render(
        request,
        "verify_pickup_otp.html",
        {
            "assignment": assignment,
            "message": message
        }
    )
