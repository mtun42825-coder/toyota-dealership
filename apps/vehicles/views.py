from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import Favorite, Vehicle


def inventory(request):
    qs = Vehicle.objects.all().select_related().prefetch_related("features")
    params = request.GET
    search = params.get("q", "").strip()
    if search:
        qs = qs.filter(
            Q(model_name__icontains=search)
            | Q(variant__icontains=search)
            | Q(description__icontains=search)
            | Q(color__icontains=search)
        )
    for key, field in [
        ("model", "model_name__iexact"),
        ("condition", "condition"),
        ("body_type", "body_type"),
        ("fuel_type", "fuel_type"),
        ("transmission", "transmission"),
        ("availability", "availability"),
        ("color", "color__iexact"),
    ]:
        value = params.get(key, "").strip()
        if value:
            qs = qs.filter(**{field: value})
    for key, field, lookup in [
        ("year", "year", "exact"),
        ("price_min", "price", "gte"),
        ("price_max", "price", "lte"),
        ("mileage_max", "mileage_km", "lte"),
    ]:
        value = params.get(key, "").strip()
        if value:
            try:
                qs = qs.filter(**{field + "__" + lookup: int(value)})
            except (TypeError, ValueError):
                pass
    sort = params.get("sort", "newest")
    sort_map = {
        "newest": "-created_at",
        "price_low": "price",
        "price_high": "-price",
        "mileage": "mileage_km",
    }
    qs = qs.order_by(sort_map.get(sort, "-created_at"))
    paginator = Paginator(qs, 9)
    page_obj = paginator.get_page(params.get("page"))
    context = {
        "page_obj": page_obj,
        "vehicles": page_obj.object_list,
        "result_count": paginator.count,
        "models": Vehicle.objects.values_list("model_name", flat=True)
        .distinct()
        .order_by("model_name"),
        "body_types": Vehicle.BodyType.choices,
        "fuel_types": Vehicle.FuelType.choices,
        "transmissions": Vehicle.Transmission.choices,
        "conditions": Vehicle.Condition.choices,
        "availability_choices": Vehicle.Availability.choices,
        "sort": sort,
    }
    return render(request, "vehicles/inventory.html", context)


def detail(request, slug):
    vehicle = get_object_or_404(
        Vehicle.objects.prefetch_related("features", "gallery_images"), slug=slug
    )
    viewed = request.session.get("recently_viewed", [])
    viewed = [item for item in viewed if item != vehicle.pk]
    viewed.insert(0, vehicle.pk)
    request.session["recently_viewed"] = viewed[:6]
    related = Vehicle.objects.filter(model_name=vehicle.model_name).exclude(
        pk=vehicle.pk
    )[:3]
    if related.count() < 3:
        related = (
            Vehicle.objects.filter(body_type=vehicle.body_type)
            .exclude(pk=vehicle.pk)
            .exclude(pk__in=related.values_list("pk", flat=True))[:3]
        )
    return render(
        request,
        "vehicles/detail.html",
        {"vehicle": vehicle, "related_vehicles": related},
    )


@require_POST
@login_required
def toggle_favorite(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    favorite, created = Favorite.objects.get_or_create(
        user=request.user, vehicle=vehicle
    )
    if not created:
        favorite.delete()
        messages.info(request, "Removed from your saved cars.")
    else:
        messages.success(request, "Saved to your favorite cars.")
    return redirect(
        request.POST.get("next") or "vehicles:detail",
        **(
            {"slug": vehicle.slug}
            if request.POST.get("next") != "vehicles:favorites"
            else {}
        )
    )


@login_required
def favorites(request):
    vehicles = Vehicle.objects.filter(favorited_by__user=request.user).prefetch_related(
        "features"
    )
    return render(request, "vehicles/favorites.html", {"vehicles": vehicles})


@require_POST
def toggle_compare(request, pk):
    vehicle = get_object_or_404(Vehicle, pk=pk)
    compared = request.session.get("compare", [])
    if pk in compared:
        compared.remove(pk)
        messages.info(request, "Removed from comparison.")
    elif len(compared) >= 3:
        messages.warning(
            request,
            "You can compare up to 3 vehicles at a time. Remove one to add another.",
        )
    else:
        compared.append(pk)
        messages.success(request, "Added to your comparison list.")
    request.session["compare"] = compared
    return redirect(request.POST.get("next") or "vehicles:compare")


def compare(request):
    ids = request.session.get("compare", [])[:3]
    vehicles = list(Vehicle.objects.filter(pk__in=ids).prefetch_related("features"))
    order = {pk: i for i, pk in enumerate(ids)}
    vehicles.sort(key=lambda vehicle: order.get(vehicle.pk, 99))
    return render(request, "vehicles/compare.html", {"vehicles": vehicles})
