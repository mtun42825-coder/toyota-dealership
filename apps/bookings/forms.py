from django import forms
from django.utils import timezone
from .models import TestDriveBooking


class TestDriveBookingForm(forms.ModelForm):
    class Meta:
        model = TestDriveBooking
        fields = (
            "customer_name",
            "email",
            "phone",
            "preferred_date",
            "preferred_time",
            "message",
        )
        widgets = {
            "customer_name": forms.TextInput(attrs={"autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "phone": forms.TextInput(attrs={"autocomplete": "tel"}),
            "preferred_date": forms.DateInput(
                attrs={"type": "date", "min": timezone.localdate().isoformat()}
            ),
            "preferred_time": forms.TimeInput(attrs={"type": "time"}),
            "message": forms.Textarea(
                attrs={"rows": 3, "placeholder": "Anything you'd like us to know?"}
            ),
        }

    def clean_preferred_date(self):
        value = self.cleaned_data["preferred_date"]
        if value < timezone.localdate():
            raise forms.ValidationError("Choose today or a future date.")
        return value
