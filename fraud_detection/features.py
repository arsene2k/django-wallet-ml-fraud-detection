
from datetime import timedelta

from django.db.models import Avg
from django.utils import timezone

from payapp.models import Transaction
from conversion.views import convert_currency


def get_transaction_features(sender, receiver, amount):

    now = timezone.now()

    # Normalise amount and available balance to GBP
    amount_gbp = convert_currency(
        sender.currency,
        'GBP',
        amount
    )

    balance_gbp = convert_currency(
        sender.currency,
        'GBP',
        sender.balance
    )

    # Calculate proportion of available balance
    if balance_gbp <= 0:
        raise ValueError("Invalid sender balance")

    amount_to_balance_ratio = (
        amount_gbp / balance_gbp
    )

    # Retrieve reliably recorded completed payments
    transaction_history = Transaction.objects.filter(
        sender=sender,
        status='completed',
        completed_at__isnull=False,
        amount_gbp__isnull=False
    )

    # Count payments made within the last hour
    recent_transactions = transaction_history.filter(
        completed_at__gte=now - timedelta(hours=1)
    ).count()

    # Calculate account age
    account_age_days = max(
        0,
        (now - sender.date_joined).days
    )

    # Check whether the recipient is unfamiliar
    new_recipient = not transaction_history.filter(
        receiver=receiver
    ).exists()

    # Calculate average previous payment amount
    average_amount = transaction_history.aggregate(
        average=Avg('amount_gbp')
    )['average']

    if average_amount is None:
        average_amount = 0

    # Return the seven model features
    return {
        "amount_gbp": float(amount_gbp),

        "sender_balance_gbp": float(balance_gbp),

        "amount_to_balance_ratio": float(
            amount_to_balance_ratio
        ),

        "transactions_last_hour": recent_transactions,

        "account_age_days": account_age_days,

        "new_recipient": int(new_recipient),

        "average_previous_amount_gbp": float(
            average_amount
        )
    }
