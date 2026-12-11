from django.urls import path
from . import views

app_name = "vehicles"
urlpatterns = [
    path("", views.inventory, name="inventory"),
    path("compare/", views.compare, name="compare"),
    path("compare/<int:pk>/toggle/", views.toggle_compare, name="toggle_compare"),
    path("favorites/", views.favorites, name="favorites"),
    path("favorites/<int:pk>/toggle/", views.toggle_favorite, name="toggle_favorite"),
    path("<slug:slug>/", views.detail, name="detail"),
]
