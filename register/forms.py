from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser

# This form is used during user registration
# It extends Django's built-in UserCreationForm and adds extra fields
class RegisterForm(UserCreationForm):
    # Email is required for sign up
    email = forms.EmailField(required=True)

    # User chooses their account currency (GBP, USD, or EUR)
    currency = forms.ChoiceField(choices=CustomUser._meta.get_field('currency').choices)

    class Meta:
        # We're registering users using our CustomUser model
        model = CustomUser

        # Fields shown on the registration page
        fields = ['username', 'first_name', 'last_name', 'email', 'currency', 'password1', 'password2']
