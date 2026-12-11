from django.contrib import admin
from .models import VehicleInquiry


@admin.register(VehicleInquiry)
class VehicleInquiryAdmin(admin.ModelAdmin):
    list_display = ("customer_name", "subject", "vehicle", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("customer_name", "email", "phone", "subject", "message")
    list_editable = ("status",)
    readonly_fields = ("created_at", "updated_at")
