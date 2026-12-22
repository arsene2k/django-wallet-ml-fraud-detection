
import logging

from decimal import Decimal, InvalidOperation

from django.db import transaction
from django.utils import timezone

from register.models import CustomUser
from conversion.views import convert_currency

from fraud_detection.features import (
    get_transaction_features
)

from fraud_detection.predictor import predict_fraud
from fraud_detection.models import FraudAssessment

from .models import Transaction


logger = logging.getLogger(__name__)


class PaymentError(ValueError):
    pass


def validate_amount(amount):

    try:
        amount = Decimal(str(amount))

        if not amount.is_finite() or amount <= 0:
            raise PaymentError("Invalid payment amount.")

        rounded = amount.quantize(Decimal("0.01"))

        if amount != rounded:
            raise PaymentError(
                "Only two decimal places are allowed."
            )

        return rounded

    except InvalidOperation:
        raise PaymentError("Invalid payment amount.")


def get_locked_users(sender_id, receiver_id):

    if sender_id == receiver_id:
        raise PaymentError(
            "You cannot send money to yourself."
        )

    users = {
        user.pk: user
        for user in CustomUser.objects
        .select_for_update()
        .filter(pk__in=[sender_id, receiver_id])
        .order_by('pk')
    }

    if sender_id not in users or receiver_id not in users:
        raise PaymentError("User not found.")

    return users[sender_id], users[receiver_id]


def complete_payment(
    sender,
    receiver,
    source_amount,
    destination_amount,
    message="",
    existing_transaction=None
):

    source_amount = validate_amount(source_amount)

    destination_amount = validate_amount(
        destination_amount
    )

    sender_balance = Decimal(str(sender.balance))

    receiver_balance = Decimal(str(receiver.balance))

    # Validate available funds
    if sender_balance < source_amount:
        raise PaymentError("Insufficient balance.")

    # Extract ML features BEFORE changing balances
    features = get_transaction_features(
        sender,
        receiver,
        source_amount
    )

    # Run machine learning prediction
    try:
        prediction = predict_fraud(features)

    except Exception:
        logger.exception("Fraud assessment failed")

        # Do not incorrectly classify unavailable
        # ML predictions as low risk
        prediction = {
            "risk_score": None,
            "risk_level": "UNASSESSED",
            "is_suspicious": False,
            "alert_threshold": None
        }

    # Update wallet balances
    sender.balance = sender_balance - source_amount

    receiver.balance = (
        receiver_balance + destination_amount
    )

    sender.save(update_fields=['balance'])

    receiver.save(update_fields=['balance'])

    # Use existing request or create new payment
    payment = existing_transaction

    if payment is None:
        payment = Transaction(
            sender=sender,
            receiver=receiver,
            type='payment',
            message=message
        )

    # Save transaction information
    payment.amount = destination_amount

    payment.source_amount = source_amount

    payment.source_currency = sender.currency

    payment.destination_currency = receiver.currency

    payment.amount_gbp = convert_currency(
        sender.currency,
        'GBP',
        source_amount
    )

    payment.status = 'completed'

    payment.completed_at = timezone.now()

    payment.save()

    # Store fraud assessment
    FraudAssessment.objects.create(
        transaction=payment,

        risk_score=prediction["risk_score"],

        risk_level=prediction["risk_level"],

        is_suspicious=prediction["is_suspicious"],

        alert_threshold=prediction["alert_threshold"],

        features=features
    )

    return payment


# Process direct money transfers
@transaction.atomic
def send_payment(
    sender_id,
    receiver_id,
    amount,
    message=""
):

    amount = validate_amount(amount)

    sender, receiver = get_locked_users(
        sender_id,
        receiver_id
    )

    converted_amount = convert_currency(
        sender.currency,
        receiver.currency,
        amount
    )

    return complete_payment(
        sender=sender,
        receiver=receiver,
        source_amount=amount,
        destination_amount=converted_amount,
        message=message
    )


# Process accepted payment requests
@transaction.atomic
def accept_payment_request(user_id, transaction_id):

    try:
        payment_request = (
            Transaction.objects
            .select_for_update()
            .get(
                pk=transaction_id,
                type='request',
                status='pending',
                sender_id=user_id
            )
        )

    except Transaction.DoesNotExist:
        raise PaymentError(
            "Payment request is unavailable or invalid."
        )

    sender, receiver = get_locked_users(
        payment_request.sender_id,
        payment_request.receiver_id
    )

    # Requested amount belongs to recipient's currency
    requested_amount = validate_amount(
        payment_request.amount
    )

    # Calculate how much the payer must send
    source_amount = convert_currency(
        receiver.currency,
        sender.currency,
        requested_amount
    )

    return complete_payment(
        sender=sender,
        receiver=receiver,
        source_amount=source_amount,
        destination_amount=requested_amount,
        existing_transaction=payment_request
    )
