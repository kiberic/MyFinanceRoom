from django import forms 
from .models import User

class RegisterForm(forms.ModelForm):
    email = forms.EmailField(max_length=100)
    password = forms.CharField(widget=forms.PasswordInput)
    class Meta:
        model = User
        fields = ("fname", "lname", "age", "phone", "country", "city", "email", "password",)

class EditForm(forms.ModelForm):
    email = forms.EmailField(max_length=100)
    password = forms.CharField(widget=forms.PasswordInput)
    class Meta:
        model = User
        fields = ("fname", "lname", "age", "phone", "country", "city", "email", "password",)

    