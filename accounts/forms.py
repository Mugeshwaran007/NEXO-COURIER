from django import forms
from .models import CustomUser, CustomerProfile, ComplaintMessage


class PickupOTPForm(forms.Form):

    otp = forms.CharField(
        max_length=6
    )
class RegisterForm(forms.ModelForm):

    password1 = forms.CharField(
        widget=forms.PasswordInput()
    )

    password2 = forms.CharField(
        widget=forms.PasswordInput()
    )

    class Meta:

        model = CustomUser

        fields = [
            "first_name",
            "last_name",
            "email",
            "phone",
        ]

    def clean(self):

        cleaned_data = super().clean()

        p1 = cleaned_data.get("password1")
        p2 = cleaned_data.get("password2")

        if p1 != p2:

            raise forms.ValidationError(
                "Passwords do not match"
            )

        return cleaned_data

class StaffAgentCreationForm(forms.ModelForm):
    """
    Used by the ADMIN to create accounts for
    Staff (hub employees) and Delivery Agents.
    """

    password1 = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )

    password2 = forms.CharField(
        label="Confirm Password",
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )

    role = forms.ChoiceField(
        choices=(
            ('STAFF', 'Staff'),
            ('AGENT', 'Delivery Agent'),
        ),
        widget=forms.Select(attrs={"class": "form-select"})
    )

    employee_id = forms.CharField(
        max_length=20,
        required=False,
        help_text="Required for Staff accounts.",
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    vehicle_type = forms.ChoiceField(
        choices=(
            ('BIKE', 'Bike'),
            ('VAN', 'Van'),
            ('BICYCLE', 'Bicycle'),
        ),
        required=False,
        help_text="Required for Agent accounts.",
        widget=forms.Select(attrs={"class": "form-select"})
    )

    class Meta:

        model = CustomUser

        fields = [
            "first_name",
            "last_name",
            "email",
            "phone",
        ]

        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
        }

    def clean(self):

        cleaned_data = super().clean()

        p1 = cleaned_data.get("password1")
        p2 = cleaned_data.get("password2")

        if p1 != p2:

            raise forms.ValidationError(
                "Passwords do not match"
            )

        role = cleaned_data.get("role")

        if role == "STAFF" and not cleaned_data.get("employee_id"):

            raise forms.ValidationError(
                "Employee ID is required for Staff accounts."
            )

        return cleaned_data

    def clean_email(self):

        email = self.cleaned_data.get("email")

        if CustomUser.objects.filter(email__iexact=email).exists():

            raise forms.ValidationError(
                "A user with this email already exists."
            )

        return email


class ProfileEditForm(forms.ModelForm):
    """
    Lets a logged in user edit their own personal
    details. Email is intentionally excluded -
    it cannot be changed here.
    """

    class Meta:

        model = CustomUser

        fields = [
            "first_name",
            "last_name",
            "phone",
            "profile_photo",
        ]

        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "profile_photo": forms.FileInput(attrs={"class": "form-control"}),
        }


class CustomerAddressForm(forms.ModelForm):

    class Meta:

        model = CustomerProfile

        fields = [
            "address",
            "city",
            "pincode",
        ]

        widgets = {
            "address": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "city": forms.TextInput(attrs={"class": "form-control"}),
            "pincode": forms.TextInput(attrs={"class": "form-control"}),
        }


class ComplaintForm(forms.ModelForm):

    class Meta:

        model = ComplaintMessage

        fields = [
            "name",
            "email",
            "phone",
            "awb_number",
            "subject",
            "message",
        ]

        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "awb_number": forms.TextInput(attrs={"class": "form-control"}),
            "subject": forms.TextInput(attrs={"class": "form-control"}),
            "message": forms.Textarea(attrs={"class": "form-control", "rows": 5}),
        }


class PasswordResetRequestForm(forms.Form):

    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": "form-control"})
    )


class PasswordResetConfirmForm(forms.Form):

    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": "form-control"})
    )

    otp = forms.CharField(
        max_length=6,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    new_password1 = forms.CharField(
        label="New Password",
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )

    new_password2 = forms.CharField(
        label="Confirm New Password",
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )

    def clean(self):

        cleaned_data = super().clean()

        p1 = cleaned_data.get("new_password1")
        p2 = cleaned_data.get("new_password2")

        if p1 != p2:

            raise forms.ValidationError(
                "Passwords do not match"
            )

        return cleaned_data


class PasswordChangeOTPForm(forms.Form):
    """
    Step 1: request an OTP to be sent to the
    logged-in user's email to change password.
    """

    current_password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )


class PasswordChangeConfirmForm(forms.Form):
    """
    Step 2: confirm the OTP and set the new password.
    """

    otp = forms.CharField(
        max_length=6,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    new_password1 = forms.CharField(
        label="New Password",
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )

    new_password2 = forms.CharField(
        label="Confirm New Password",
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )

    def clean(self):

        cleaned_data = super().clean()

        p1 = cleaned_data.get("new_password1")
        p2 = cleaned_data.get("new_password2")

        if p1 != p2:

            raise forms.ValidationError(
                "Passwords do not match"
            )

        return cleaned_data
