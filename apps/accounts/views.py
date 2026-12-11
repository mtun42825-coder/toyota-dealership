from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render
from apps.core.models import CustomerProfile
from .forms import CustomerProfileForm, RegistrationForm, UserProfileForm


class CustomerLoginView(LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True


class CustomerLogoutView(LogoutView):
    next_page = "core:home"


def register(request):
    if request.user.is_authenticated:
        return redirect("core:home")
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        CustomerProfile.objects.create(user=user)
        login(request, user)
        messages.success(request, "Welcome — your account is ready.")
        return redirect("core:home")
    return render(request, "accounts/register.html", {"form": form})


@login_required
def profile(request):
    profile, _ = CustomerProfile.objects.get_or_create(user=request.user)
    user_form = UserProfileForm(request.POST or None, instance=request.user)
    profile_form = CustomerProfileForm(
        request.POST or None, instance=profile, prefix="profile"
    )
    if request.method == "POST" and user_form.is_valid() and profile_form.is_valid():
        user_form.save()
        profile_form.save()
        messages.success(request, "Your profile has been updated.")
        return redirect("accounts:profile")
    return render(
        request,
        "accounts/profile.html",
        {
            "user_form": user_form,
            "profile_form": profile_form,
            "bookings": request.user.test_drive_bookings.select_related("vehicle")[:5],
            "inquiries": request.user.vehicle_inquiries.select_related("vehicle")[:5],
            "favorites_count": request.user.vehicle_favorites.count(),
        },
    )
