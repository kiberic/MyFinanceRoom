from django import forms
from .models import Currency
from decimal import Decimal

class TransferForm(forms.Form):
    summ = forms.DecimalField(
        max_digits=12, 
        decimal_places=2,
        min_value=Decimal("0.01"),
        max_value=Decimal("300000.00"),
        label="Сумма"
    )
    phone = forms.CharField(
        max_length=20, 
        label="Телефон получателя"
    )
    fname = forms.CharField(
        max_length=25,
        label="Имя"
    )
    currency = forms.ModelChoiceField(
        queryset=Currency.objects.all(),
        label="Валюта"
    )
    comment = forms.CharField(
        max_length=255, 
        required=False,
        widget=forms.Textarea,
        label="Комментарий"
    )