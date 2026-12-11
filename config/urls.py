from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("", include("apps.core.urls")),
    path("cars/", include("apps.vehicles.urls")),
    path("account/", include("apps.accounts.urls")),
    path("bookings/", include("apps.bookings.urls")),
    path("inquiries/", include("apps.inquiries.urls")),
    path("staff/", include("apps.dashboard.urls")),
    path(
        "robots.txt",
        TemplateView.as_view(template_name="robots.txt", content_type="text/plain"),
    ),
]
handler404 = "apps.core.views.not_found"
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
