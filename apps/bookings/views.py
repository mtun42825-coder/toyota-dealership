from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from apps.vehicles.models import Vehicle
from .forms import TestDriveBookingForm


@login_required
def request_test_drive(request, slug):
    vehicle = get_object_or_404(Vehicle, slug=slug)
    initial = {
        "customer_name": request.user.get_full_name(),
        "email": request.user.email,
    }
    try:
        initial["phone"] = request.user.customer_profile.phone
    except Exception:
        pass
    form = TestDriveBookingForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        booking = form.save(commit=False)
        booking.vehicle = vehicle
        booking.customer = request.user
        booking.save()
        messages.success(
            request,
            "Your test drive request is in. We’ll confirm your appointment shortly.",
        )
        return redirect("accounts:profile")
    return render(request, "bookings/request.html", {"form": form, "vehicle": vehicle})
