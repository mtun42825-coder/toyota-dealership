from django.contrib import admin
from .models import Favorite, Vehicle, VehicleFeature, VehicleImage


class VehicleImageInline(admin.TabularInline):
    model = VehicleImage
    extra = 1
    fields = ("image", "alt_text", "sort_order")


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = (
        "display_title",
        "price",
        "condition",
        "availability",
        "stock_quantity",
        "is_featured",
        "created_at",
    )
    list_filter = (
        "availability",
        "condition",
        "body_type",
        "fuel_type",
        "transmission",
        "is_featured",
    )
    search_fields = ("model_name", "variant", "year", "color", "description")
    list_editable = ("availability", "stock_quantity", "is_featured")
    prepopulated_fields = {"slug": ("year", "model_name", "variant")}
    filter_horizontal = ("features",)
    inlines = [VehicleImageInline]
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        (
            "Vehicle",
            {
                "fields": (
                    ("model_name", "variant", "year"),
                    "slug",
                    ("price", "condition", "availability"),
                    "main_image",
                    "description",
                    "features",
                    "is_featured",
                    "stock_quantity",
                )
            },
        ),
        (
            "Specifications",
            {
                "fields": (
                    ("body_type", "fuel_type", "transmission"),
                    ("engine_cc", "mileage_km"),
                    ("color", "drive_type", "seating_capacity"),
                )
            },
        ),
        (
            "Timestamps",
            {"fields": ("created_at", "updated_at"), "classes": ("collapse",)},
        ),
    )


@admin.register(VehicleFeature)
class VehicleFeatureAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(VehicleImage)
class VehicleImageAdmin(admin.ModelAdmin):
    list_display = ("vehicle", "alt_text", "sort_order")
    list_filter = ("vehicle__model_name",)


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ("user", "vehicle", "created_at")
    list_filter = ("created_at",)
    search_fields = ("user__username", "vehicle__model_name")
