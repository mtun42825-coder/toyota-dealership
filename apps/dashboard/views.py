import csv
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from apps.bookings.models import TestDriveBooking
from apps.inquiries.models import VehicleInquiry
from apps.vehicles.models import Vehicle

staff_required = user_passes_test(
    lambda user: user.is_authenticated and user.is_staff, login_url="accounts:login"
)


@staff_required
def index(request):
    stats = {
        "vehicles": Vehicle.objects.count(),
        "available": Vehicle.objects.filter(availability="available").count(),
        "reserved": Vehicle.objects.filter(availability="reserved").count(),
        "sold": Vehicle.objects.filter(availability="sold").count(),
        "customers": User.objects.filter(is_staff=False, is_superuser=False).count(),
        "bookings": TestDriveBooking.objects.count(),
        "pending_bookings": TestDriveBooking.objects.filter(status="pending").count(),
        "new_inquiries": VehicleInquiry.objects.filter(status="new").count(),
    }
    return render(
        request,
        "dashboard/index.html",
        {
            "stats": stats,
            "bookings": TestDriveBooking.objects.select_related("vehicle")[:8],
            "inquiries": VehicleInquiry.objects.select_related("vehicle")[:8],
        },
    )


@staff_required
def bookings(request):
    items = TestDriveBooking.objects.select_related("vehicle", "customer")
    status = request.GET.get("status", "")
    if status in dict(TestDriveBooking.Status.choices):
        items = items.filter(status=status)
    return render(
        request,
        "dashboard/bookings.html",
        {"items": items, "statuses": TestDriveBooking.Status.choices},
    )


@require_POST
@staff_required
def update_booking(request, pk):
    booking = get_object_or_404(TestDriveBooking, pk=pk)
    status = request.POST.get("status")
    if status in dict(TestDriveBooking.Status.choices):
        booking.status = status
        booking.save(update_fields=["status", "updated_at"])
        messages.success(request, "Booking status updated.")
    else:
        messages.error(request, "Choose a valid booking status.")
    return redirect(request.POST.get("next") or "dashboard:bookings")


@staff_required
def inquiries(request):
    items = VehicleInquiry.objects.select_related("vehicle", "customer")
    status = request.GET.get("status", "")
    if status in dict(VehicleInquiry.Status.choices):
        items = items.filter(status=status)
    return render(
        request,
        "dashboard/inquiries.html",
        {"items": items, "statuses": VehicleInquiry.Status.choices},
    )


@require_POST
@staff_required
def update_inquiry(request, pk):
    inquiry = get_object_or_404(VehicleInquiry, pk=pk)
    status = request.POST.get("status")
    if status in dict(VehicleInquiry.Status.choices):
        inquiry.status = status
        inquiry.save(update_fields=["status", "updated_at"])
        messages.success(request, "Inquiry status updated.")
    else:
        messages.error(request, "Choose a valid inquiry status.")
    return redirect(request.POST.get("next") or "dashboard:inquiries")


def _csv_cell(value):
    text = "" if value is None else str(value)
    if text.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + text
    return text


@staff_required
def reports(request):
    totals = {
        "vehicles": Vehicle.objects.count(),
        "available": Vehicle.objects.filter(availability="available").count(),
        "reserved": Vehicle.objects.filter(availability="reserved").count(),
        "sold": Vehicle.objects.filter(availability="sold").count(),
        "bookings": TestDriveBooking.objects.count(),
        "pending_bookings": TestDriveBooking.objects.filter(status="pending").count(),
        "inquiries": VehicleInquiry.objects.count(),
        "new_inquiries": VehicleInquiry.objects.filter(status="new").count(),
    }
    report_type = request.GET.get("export", "")
    reports = {
        "vehicles": (
            "vehicle-inventory.csv",
            [
                "ID",
                "Model",
                "Variant",
                "Year",
                "Price",
                "Condition",
                "Availability",
                "Stock",
                "Mileage (km)",
            ],
            Vehicle.objects.order_by("model_name", "year").values_list(
                "id",
                "model_name",
                "variant",
                "year",
                "price",
                "condition",
                "availability",
                "stock_quantity",
                "mileage_km",
            ),
        ),
        "bookings": (
            "test-drive-bookings.csv",
            [
                "ID",
                "Customer",
                "Email",
                "Phone",
                "Vehicle",
                "Preferred date",
                "Preferred time",
                "Status",
                "Submitted",
            ],
            TestDriveBooking.objects.select_related("vehicle")
            .order_by("-created_at")
            .values_list(
                "id",
                "customer_name",
                "email",
                "phone",
                "vehicle__model_name",
                "preferred_date",
                "preferred_time",
                "status",
                "created_at",
            ),
        ),
        "inquiries": (
            "customer-inquiries.csv",
            [
                "ID",
                "Customer",
                "Email",
                "Phone",
                "Subject",
                "Vehicle",
                "Status",
                "Message",
                "Submitted",
            ],
            VehicleInquiry.objects.select_related("vehicle")
            .order_by("-created_at")
            .values_list(
                "id",
                "customer_name",
                "email",
                "phone",
                "subject",
                "vehicle__model_name",
                "status",
                "message",
                "created_at",
            ),
        ),
    }
    if report_type in reports:
        filename, headers, rows = reports[report_type]
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="{}"'.format(filename)
        writer = csv.writer(response)
        writer.writerow(headers)
        for row in rows.iterator():
            writer.writerow([_csv_cell(value) for value in row])
        return response
    return render(request, "dashboard/reports.html", {"totals": totals})
