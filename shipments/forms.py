from django import forms
from django.utils import timezone
from .models import Parcel


class ParcelBookingForm(forms.ModelForm):

    class Meta:

        model = Parcel

        fields = [

            'receiver_name',

            'receiver_phone',
            'receiver_email',

            'receiver_address',

            'receiver_pincode',

            'weight_kg',

            'service_type',

            'parcel_image',

            'pickup_date',

            'pickup_time',

            'pickup_location',
        ]
    def clean_pickup_date(self):

        date = self.cleaned_data.get(
            'pickup_date'
        )

        if date and date < timezone.now().date():

            raise forms.ValidationError(
                "Pickup date cannot be in the past."
            )

        return date