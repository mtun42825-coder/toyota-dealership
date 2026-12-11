from django.urls import path
from . import views

app_name = "inquiries"
urlpatterns = [
    path("vehicle/<slug:slug>/", views.request_information, name="vehicle_request"),
    path("", views.request_information, name="contact_request"),
]
