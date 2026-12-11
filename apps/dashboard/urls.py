from django.urls import path
from . import views

app_name = "dashboard"
urlpatterns = [
    path("", views.index, name="index"),
    path("bookings/", views.bookings, name="bookings"),
    path("bookings/<int:pk>/status/", views.update_booking, name="update_booking"),
    path("inquiries/", views.inquiries, name="inquiries"),
    path("inquiries/<int:pk>/status/", views.update_inquiry, name="update_inquiry"),
    path("reports/", views.reports, name="reports"),
]
