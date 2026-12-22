
from django import forms
from decimal import Decimal


class SendMoneyForm(forms.Form):

    recipient_email = forms.EmailField(
        label="Recipient's Email"
    )

    amount = forms.DecimalField(
        min_value=Decimal("0.01"),
        max_digits=18,
        decimal_places=2,
        label="Amount to Send"
    )

    message = forms.CharField(
        required=False,
        max_length=500,
        widget=forms.Textarea(
            attrs={'rows': 2}
        ),
        label="Optional Message"
    )


class RequestMoneyForm(forms.Form):

    recipient_email = forms.EmailField(
        label="Request From (Email)"
    )

    amount = forms.DecimalField(
        min_value=Decimal("0.01"),
        max_digits=18,
        decimal_places=2,
        label="Amount Requested"
    )

    message = forms.CharField(
        required=False,
        max_length=500,
        widget=forms.Textarea(
            attrs={'rows': 2}
        ),
        label="Optional Message"
    )
