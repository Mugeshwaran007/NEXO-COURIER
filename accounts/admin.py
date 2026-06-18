from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (
    CustomUser,
    CustomerProfile,
    StaffProfile,
    DeliveryAgentProfile,
    EmailOTP,
    ComplaintMessage,
)


admin.site.register(CustomUser, UserAdmin)
admin.site.register(CustomerProfile)
admin.site.register(StaffProfile)
admin.site.register(DeliveryAgentProfile)
admin.site.register(EmailOTP)


@admin.register(ComplaintMessage)
class ComplaintMessageAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "email",
        "subject",
        "awb_number",
        "status",
        "created_at",
    )

    list_filter = ("status",)

    search_fields = ("name", "email", "awb_number", "message")