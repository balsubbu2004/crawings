from django import forms
from django.core.validators import RegexValidator
from django.utils import timezone
from .models import Order

class OrderForm(forms.ModelForm):
    phone = forms.CharField(label="WhatsApp number (10 digits)",
        validators=[RegexValidator(r"^[6-9]\d{9}$", "Enter a 10-digit mobile number.")])

    class Meta:
        model = Order
        fields = ["name", "phone", "date_needed", "address", "notes"]
        labels = {"name": "Your name", "date_needed": "Date needed",
                  "address": "Delivery address", "notes": "Message on cake or other requests"}
        widgets = {"date_needed": forms.DateInput(attrs={"type": "date"}),
                   "address": forms.Textarea(attrs={"rows": 2}),
                   "notes": forms.Textarea(attrs={"rows": 2})}

    def clean_date_needed(self):
        day = self.cleaned_data["date_needed"]
        if day < timezone.localdate():
            raise forms.ValidationError("Choose today or a later date.")
        return day
