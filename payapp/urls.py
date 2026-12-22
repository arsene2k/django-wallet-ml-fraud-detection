
from django.urls import path

from .views import (
    dashboard_view,
    send_money_view,
    request_money_view,
    accept_request_view,
    reject_request_view
)

from fraud_detection.views import (
    admin_panel_view,
    review_fraud_alert
)


urlpatterns = [

    path(
        'dashboard/',
        dashboard_view,
        name='dashboard'
    ),

    path(
        'send/',
        send_money_view,
        name='send_money'
    ),

    path(
        'request/',
        request_money_view,
        name='request_money'
    ),

    path(
        'request/accept/<int:tx_id>/',
        accept_request_view,
        name='accept_request'
    ),

    path(
        'request/reject/<int:tx_id>/',
        reject_request_view,
        name='reject_request'
    ),

    path(
        'admin-panel/',
        admin_panel_view,
        name='admin_panel'
    ),

    path(
        'fraud-alerts/<int:assessment_id>/review/',
        review_fraud_alert,
        name='review_fraud_alert'
    ),
]
