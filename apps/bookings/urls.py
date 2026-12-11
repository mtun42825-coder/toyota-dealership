from django.urls import path
from . import views

app_name = "bookings"
urlpatterns = [path("request/<slug:slug>/", views.request_test_drive, name="request")]
