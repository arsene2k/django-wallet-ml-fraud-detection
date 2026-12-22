
from django.db import models
from register.models import CustomUser


class Transaction(models.Model):

    TRANSACTION_TYPES = [
        ('payment', 'Payment'),
        ('request', 'Request'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('rejected', 'Rejected'),
    ]

    sender = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='sent_transactions'
    )

    receiver = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='received_transactions'
    )

    amount = models.DecimalField(
        max_digits=18,
        decimal_places=2
    )

    source_amount = models.DecimalField(
        max_digits=18,
        decimal_places=2,
        null=True,
        blank=True
    )

    source_currency = models.CharField(
        max_length=3,
        blank=True,
        default=''
    )

    destination_currency = models.CharField(
        max_length=3,
        blank=True,
        default=''
    )

    amount_gbp = models.DecimalField(
        max_digits=18,
        decimal_places=2,
        null=True,
        blank=True
    )

    type = models.CharField(
        max_length=10,
        choices=TRANSACTION_TYPES
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='pending'
    )

    timestamp = models.DateTimeField(
        auto_now_add=True
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    message = models.TextField(blank=True)

    def __str__(self):

        return (
            f"{self.sender.username} -> "
            f"{self.receiver.username}: "
            f"{self.amount} ({self.status})"
        )
