
from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from register.models import CustomUser
from payapp.models import Transaction
from payapp.services import send_payment, PaymentError
from fraud_detection.models import FraudAssessment


class FraudDetectionTests(TestCase):

    def setUp(self):

        self.sender = CustomUser.objects.create_user(
            username="test_sender",
            email="sender@example.com",
            password="TestPassword123!",
            currency="GBP",
            balance=Decimal("750.00"),
            date_joined=timezone.now() - timedelta(days=5)
        )

        self.receiver = CustomUser.objects.create_user(
            username="test_receiver",
            email="receiver@example.com",
            password="TestPassword123!",
            currency="GBP",
            balance=Decimal("750.00")
        )

        self.previous_recipient = CustomUser.objects.create_user(
            username="previous_recipient",
            email="previous@example.com",
            password="TestPassword123!",
            currency="GBP"
        )

        self.admin = CustomUser.objects.create_user(
            username="test_admin",
            email="admin@example.com",
            password="TestPassword123!",
            is_staff=True
        )

    # Test normal payment
    def test_normal_payment(self):

        self.sender.date_joined = (
            timezone.now() - timedelta(days=365)
        )

        self.sender.save(update_fields=['date_joined'])

        Transaction.objects.create(
            sender=self.sender,
            receiver=self.receiver,
            amount=Decimal("50.00"),
            source_amount=Decimal("50.00"),
            source_currency="GBP",
            destination_currency="GBP",
            amount_gbp=Decimal("50.00"),
            type="payment",
            status="completed",
            completed_at=timezone.now() - timedelta(minutes=10)
        )

        payment = send_payment(
            self.sender.pk,
            self.receiver.pk,
            Decimal("25.00")
        )

        assessment = FraudAssessment.objects.get(
            transaction=payment
        )

        self.assertEqual(payment.status, "completed")
        self.assertEqual(assessment.risk_level, "LOW")
        self.assertFalse(assessment.is_suspicious)

        self.sender.refresh_from_db()
        self.receiver.refresh_from_db()

        self.assertEqual(
            self.sender.balance,
            Decimal("725.00")
        )

        self.assertEqual(
            self.receiver.balance,
            Decimal("775.00")
        )

    # Create simulated high-risk transaction
    def create_suspicious_payment(self):

        for i in range(8):

            Transaction.objects.create(
                sender=self.sender,
                receiver=self.previous_recipient,
                amount=Decimal("30.00"),
                source_amount=Decimal("30.00"),
                source_currency="GBP",
                destination_currency="GBP",
                amount_gbp=Decimal("30.00"),
                type="payment",
                status="completed",
                completed_at=timezone.now() - timedelta(
                    minutes=i + 1
                )
            )

        return send_payment(
            self.sender.pk,
            self.receiver.pk,
            Decimal("700.00")
        )

    # Test suspicious payment detection
    def test_fraud_detection(self):

        payment = self.create_suspicious_payment()

        assessment = FraudAssessment.objects.get(
            transaction=payment
        )

        self.assertEqual(assessment.risk_level, "HIGH")
        self.assertTrue(assessment.is_suspicious)

    # Test insufficient balance
    def test_insufficient_balance(self):

        with self.assertRaises(PaymentError):

            send_payment(
                self.sender.pk,
                self.receiver.pk,
                Decimal("1000.00")
            )

        self.sender.refresh_from_db()

        self.assertEqual(
            self.sender.balance,
            Decimal("750.00")
        )

        self.assertEqual(
            FraudAssessment.objects.count(),
            0
        )

    # Test administrator review
    def test_administrator_review(self):

        payment = self.create_suspicious_payment()

        assessment = FraudAssessment.objects.get(
            transaction=payment
        )

        # Regular user cannot review an alert
        self.client.force_login(self.sender)

        response = self.client.post(
            reverse(
                'review_fraud_alert',
                args=[assessment.pk]
            )
        )

        self.assertEqual(response.status_code, 302)

        assessment.refresh_from_db()

        self.assertFalse(assessment.reviewed)

        # Administrator can review an alert
        self.client.force_login(self.admin)

        response = self.client.post(
            reverse(
                'review_fraud_alert',
                args=[assessment.pk]
            )
        )

        self.assertEqual(response.status_code, 302)

        assessment.refresh_from_db()

        self.assertTrue(assessment.reviewed)

        self.assertEqual(
            assessment.reviewed_by,
            self.admin
        )

        self.assertIsNotNone(
            assessment.reviewed_at
        )

    # Test accepted payment requests
    def test_payment_request_assessment(self):

        payment_request = Transaction.objects.create(
            sender=self.sender,
            receiver=self.receiver,
            amount=Decimal("10.00"),
            type="request",
            status="pending"
        )

        self.client.force_login(self.sender)

        self.client.post(
            reverse(
                'accept_request',
                args=[payment_request.pk]
            )
        )

        payment_request.refresh_from_db()

        self.assertEqual(
            payment_request.status,
            "completed"
        )

        self.assertTrue(
            FraudAssessment.objects.filter(
                transaction=payment_request,
                risk_score__isnull=False
            ).exists()
        )
