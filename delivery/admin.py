from django.contrib import admin
from .models import DeliveryAssignment
@admin.register(DeliveryAssignment)
class DeliveryAssignmentAdmin(admin.ModelAdmin):

    list_display = (
        'parcel',
        'agent',
        'is_delivered',
        'redelivery_required',
        'assigned_at'
    )

    list_filter = (
        'is_delivered',
        'redelivery_required'
    )

    search_fields = (
        'parcel__awb_number',
    )