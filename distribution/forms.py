from django import forms
from .models import Income

class IncomeForm(forms.ModelForm):
    class Meta:
        model = Income
        fields = ("source", "amount", "wallet", "currency", "date",)
        widgets = {
            "date" : forms.DateTimeInput(attrs={"type" : "datetime-local"})
        }