
from django.db import models
from django.conf import settings


class FraudAssessment(models.Model):

    RISK_LEVELS = [
        ('LOW', 'Low Risk'),
        ('MEDIUM', 'Medium Risk'),
        ('HIGH', 'High Risk'),
        ('UNASSESSED', 'Not Assessed'),
    ]

    transaction = models.OneToOneField(
        'payapp.Transaction',
        on_delete=models.CASCADE,
        related_name='fraud_assessment'
    )

    risk_score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True
    )

    risk_level = models.CharField(
        max_length=10,
        choices=RISK_LEVELS,
        default='UNASSESSED'
    )

    is_suspicious = models.BooleanField(
        default=False
    )

    alert_threshold = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True
    )

    features = models.JSONField(
        default=dict,
        blank=True
    )

    reviewed = models.BooleanField(
        default=False
    )

    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_fraud_alerts'
    )

    reviewed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return (
            f"Transaction #{self.transaction_id} - "
            f"{self.risk_level} ({self.risk_score})"
        )
