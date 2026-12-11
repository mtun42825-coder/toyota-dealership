from django import forms
from .models import VehicleInquiry


class InquiryForm(forms.ModelForm):
    class Meta:
        model = VehicleInquiry
        fields = ("customer_name", "email", "phone", "subject", "message")
        widgets = {
            "customer_name": forms.TextInput(attrs={"autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "phone": forms.TextInput(attrs={"autocomplete": "tel"}),
            "message": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": "Tell us what you would like to know...",
                }
            ),
        }
