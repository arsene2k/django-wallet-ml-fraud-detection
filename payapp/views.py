
from django.contrib.auth.decorators import login_required

from django.contrib.admin.views.decorators import (
    staff_member_required
)

from django.contrib import messages
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST

from register.models import CustomUser

from .forms import (
    SendMoneyForm,
    RequestMoneyForm
)

from .models import Transaction

from .services import (
    send_payment,
    accept_payment_request,
    PaymentError
)


# Find a user by email
def find_recipient(email):

    try:

        return CustomUser.objects.get(
            email__iexact=email,
            is_active=True
        )

    except CustomUser.DoesNotExist:

        raise PaymentError(
            "Recipient does not exist."
        )

    except CustomUser.MultipleObjectsReturned:

        raise PaymentError(
            "Multiple accounts use this email. "
            "Contact an administrator."
        )


# User dashboard
@login_required
def dashboard_view(request):

    user = request.user

    sent = user.sent_transactions.select_related(
        'receiver'
    ).order_by('-timestamp')

    received = user.received_transactions.select_related(
        'sender'
    ).order_by('-timestamp')

    pending_requests = sent.filter(
        type='request',
        status='pending'
    )

    context = {
        'balance': user.balance,
        'sent': sent,
        'received': received,
        'pending_requests': pending_requests
    }

    return render(
        request,
        'payapp/dashboard.html',
        context
    )


# Send money with automatic fraud assessment
@login_required
def send_money_view(request):

    if request.method == 'POST':

        form = SendMoneyForm(request.POST)

        if form.is_valid():

            email = form.cleaned_data['recipient_email']

            amount = form.cleaned_data['amount']

            message = form.cleaned_data['message']

            try:

                receiver = find_recipient(email)

                payment = send_payment(
                    sender_id=request.user.pk,
                    receiver_id=receiver.pk,
                    amount=amount,
                    message=message
                )

                messages.success(
                    request,
                    f"Successfully sent "
                    f"{payment.source_amount} "
                    f"{payment.source_currency} "
                    f"to {receiver.username}."
                )

                return redirect('dashboard')

            except ValueError as error:

                messages.error(
                    request,
                    str(error)
                )

    else:

        form = SendMoneyForm()

    return render(
        request,
        'payapp/send_money.html',
        {'form': form}
    )


# Request money
@login_required
def request_money_view(request):

    if request.method == 'POST':

        form = RequestMoneyForm(request.POST)

        if form.is_valid():

            requester = request.user

            email = form.cleaned_data['recipient_email']

            amount = form.cleaned_data['amount']

            message = form.cleaned_data['message']

            try:

                payer = find_recipient(email)

                if payer == requester:

                    raise PaymentError(
                        "You cannot request money "
                        "from yourself."
                    )

                Transaction.objects.create(
                    sender=payer,
                    receiver=requester,
                    amount=amount,
                    source_currency=payer.currency,
                    destination_currency=requester.currency,
                    type='request',
                    status='pending',
                    message=message
                )

                messages.success(
                    request,
                    f"Requested {amount} "
                    f"{requester.currency} "
                    f"from {payer.username}."
                )

                return redirect('dashboard')

            except PaymentError as error:

                messages.error(
                    request,
                    str(error)
                )

    else:

        form = RequestMoneyForm()

    return render(
        request,
        'payapp/request_money.html',
        {'form': form}
    )


# Accept request with automatic fraud assessment
@login_required
@require_POST
def accept_request_view(request, tx_id):

    try:

        payment = accept_payment_request(
            user_id=request.user.pk,
            transaction_id=tx_id
        )

        messages.success(
            request,
            f"Payment request accepted. "
            f"You paid {payment.source_amount} "
            f"{payment.source_currency}."
        )

    except ValueError as error:

        messages.error(
            request,
            str(error)
        )

    return redirect('dashboard')


# Reject payment request
@login_required
@require_POST
def reject_request_view(request, tx_id):

    updated = Transaction.objects.filter(
        pk=tx_id,
        sender=request.user,
        type='request',
        status='pending'
    ).update(
        status='rejected'
    )

    if updated:

        messages.info(
            request,
            "Payment request rejected."
        )

    else:

        messages.error(
            request,
            "Payment request is unavailable."
        )

    return redirect('dashboard')


# Administrator dashboard
@staff_member_required
def admin_panel_view(request):

    users = CustomUser.objects.all()

    transactions = Transaction.objects.select_related(
        'sender',
        'receiver'
    ).order_by('-timestamp')

    return render(
        request,
        'payapp/admin_panel.html',
        {
            'users': users,
            'transactions': transactions
        }
    )
