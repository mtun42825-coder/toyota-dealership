from django.contrib import admin
from .models import CustomerProfile, DealershipSettings, FAQ, Testimonial


@admin.register(DealershipSettings)
class DealershipSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        (
            "Brand",
            {
                "fields": (
                    "business_name",
                    "tagline",
                    "hero_headline",
                    "hero_description",
                )
            },
        ),
        (
            "Contact",
            {"fields": ("phone", "email", "address", "business_hours", "map_query")},
        ),
        ("Currency", {"fields": ("currency_code", "currency_symbol")}),
        ("Social links", {"fields": ("facebook_url", "instagram_url", "youtube_url")}),
    )

    def has_add_permission(self, request):
        return not DealershipSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("customer_name", "location", "rating", "is_published", "created_at")
    list_editable = ("is_published", "rating")
    list_filter = ("is_published", "rating")


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ("question", "sort_order", "is_published")
    list_editable = ("sort_order", "is_published")
    list_filter = ("is_published",)


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "preferred_language", "created_at")
    search_fields = (
        "user__username",
        "user__email",
        "user__first_name",
        "user__last_name",
        "phone",
    )
