from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from apps.vehicles.models import Vehicle
from .forms import InquiryForm


def request_information(request, slug=None):
    vehicle = get_object_or_404(Vehicle, slug=slug) if slug else None
    initial = {
        "subject": (
            "Question about {}".format(vehicle.display_title)
            if vehicle
            else "General enquiry"
        )
    }
    if request.user.is_authenticated:
        initial.update(
            {"customer_name": request.user.get_full_name(), "email": request.user.email}
        )
    form = InquiryForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        inquiry = form.save(commit=False)
        inquiry.vehicle = vehicle
        if request.user.is_authenticated:
            inquiry.customer = request.user
        inquiry.save()
        messages.success(
            request, "Your question has been sent. We’ll be in touch soon."
        )
        return (
            redirect("vehicles:detail", slug=vehicle.slug)
            if vehicle
            else redirect("core:contact")
        )
    template = "inquiries/request.html" if vehicle else "core/contact.html"
    return render(request, template, {"form": form, "vehicle": vehicle})
