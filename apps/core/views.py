from django.contrib import messages
from django.shortcuts import redirect, render
from apps.vehicles.models import Vehicle
from apps.inquiries.forms import InquiryForm
from .models import FAQ, Testimonial


def home(request):
    available = Vehicle.objects.filter(availability=Vehicle.Availability.AVAILABLE)
    recent_ids = request.session.get("recently_viewed", [])
    recent_lookup = {pk: position for position, pk in enumerate(recent_ids)}
    recently_viewed = list(
        Vehicle.objects.filter(pk__in=recent_ids).prefetch_related("features")
    )
    recently_viewed.sort(key=lambda vehicle: recent_lookup.get(vehicle.pk, 99))
    context = {
        "featured_vehicles": available.filter(is_featured=True).prefetch_related(
            "features"
        )[:4],
        "latest_vehicles": available.order_by("-created_at")[:4],
        "recently_viewed": recently_viewed[:4],
        "popular_models": list(
            available.values_list("model_name", flat=True).distinct()[:8]
        ),
        "faqs": FAQ.objects.filter(is_published=True)[:5],
        "testimonials": Testimonial.objects.filter(is_published=True)[:3],
        "inventory_count": available.count(),
    }
    return render(request, "core/home.html", context)


def about(request):
    return render(request, "core/about.html")


def services(request):
    return render(request, "core/services.html")


def contact(request):
    form = InquiryForm(request.POST or None, initial={"subject": "General enquiry"})
    if request.method == "POST" and form.is_valid():
        inquiry = form.save(commit=False)
        if request.user.is_authenticated:
            inquiry.customer = request.user
        inquiry.save()
        messages.success(
            request, "Thanks — your message has been sent. Our team will be in touch."
        )
        return redirect("core:contact")
    return render(request, "core/contact.html", {"form": form})


def finance(request):
    return render(request, "core/finance.html")


def not_found(request, exception=None):
    return render(request, "404.html", status=404)
