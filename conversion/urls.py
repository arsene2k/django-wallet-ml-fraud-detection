from django.urls import path
from .views import convert

urlpatterns = [
    path('conversion/<str:curr1>/<str:curr2>/<str:amount>/', convert),
]