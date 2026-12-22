
from django.contrib.auth.models import AbstractUser
from django.db import models


CURRENCY_CHOICES = [
    ('GBP', 'Pounds (£)'),
    ('USD', 'US Dollars ($)'),
    ('EUR', 'Euros (€)'),
]


class CustomUser(AbstractUser):

    currency = models.CharField(
        max_length=3,
        choices=CURRENCY_CHOICES,
        default='GBP'
    )

    balance = models.DecimalField(
        max_digits=18,
        decimal_places=2,
        default=0
    )

    def __str__(self):
        return (
            f"{self.username} - "
            f"{self.currency} - "
            f"{self.balance}"
        )
