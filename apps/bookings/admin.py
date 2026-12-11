from django.contrib import admin
from .models import TestDriveBooking


@admin.register(TestDriveBooking)
class TestDriveBookingAdmin(admin.ModelAdmin):
    list_display = (
        "customer_name",
        "vehicle",
        "preferred_date",
        "preferred_time",
        "status",
        "created_at",
    )
    list_filter = ("status", "preferred_date")
    search_fields = ("customer_name", "email", "phone", "vehicle__model_name")
    list_editable = ("status",)
    readonly_fields = ("created_at", "updated_at")
