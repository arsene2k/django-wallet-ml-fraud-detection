
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.db.models import Q

from register.models import CustomUser
from payapp.models import Transaction
from .models import FraudAssessment


@staff_member_required(login_url='login')
def admin_panel_view(request):

    users = CustomUser.objects.all()

    transactions = Transaction.objects.select_related(
        'sender',
        'receiver',
        'fraud_assessment',
        'fraud_assessment__reviewed_by'
    ).order_by('-timestamp')

    assessments = FraudAssessment.objects.all()

    # Dashboard statistics
    total_transactions = Transaction.objects.filter(
        status='completed'
    ).count()

    assessed_transactions = assessments.filter(
        risk_score__isnull=False
    ).count()

    high_risk_count = assessments.filter(
        is_suspicious=True
    ).count()

    pending_reviews = assessments.filter(
        is_suspicious=True,
        reviewed=False
    ).count()

    # Transaction filtering
    selected_filter = request.GET.get('risk', 'all')

    if selected_filter == 'high':
        transactions = transactions.filter(
            fraud_assessment__is_suspicious=True
        )

    elif selected_filter == 'unreviewed':
        transactions = transactions.filter(
            fraud_assessment__is_suspicious=True,
            fraud_assessment__reviewed=False
        )

    elif selected_filter == 'medium':
        transactions = transactions.filter(
            fraud_assessment__risk_level='MEDIUM'
        )

    elif selected_filter == 'low':
        transactions = transactions.filter(
            fraud_assessment__risk_level='LOW'
        )

    elif selected_filter == 'unassessed':
        transactions = transactions.filter(
            status='completed'
        ).filter(
            Q(fraud_assessment__isnull=True) |
            Q(fraud_assessment__risk_level='UNASSESSED')
        )

    else:
        selected_filter = 'all'

    context = {
        'users': users,
        'transactions': transactions,
        'total_transactions': total_transactions,
        'assessed_transactions': assessed_transactions,
        'high_risk_count': high_risk_count,
        'pending_reviews': pending_reviews,
        'selected_filter': selected_filter
    }

    return render(
        request,
        'payapp/admin_panel.html',
        context
    )


# Administrator reviews a fraud alert
@staff_member_required(login_url='login')
@require_POST
def review_fraud_alert(request, assessment_id):

    updated = FraudAssessment.objects.filter(
        pk=assessment_id,
        is_suspicious=True,
        reviewed=False
    ).update(
        reviewed=True,
        reviewed_by=request.user,
        reviewed_at=timezone.now()
    )

    if updated:
        messages.success(
            request,
            "Fraud alert marked as reviewed."
        )

    else:
        messages.error(
            request,
            "Alert unavailable or already reviewed."
        )

    return redirect('admin_panel')
