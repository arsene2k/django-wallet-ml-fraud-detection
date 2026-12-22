from django.contrib import admin
from django.urls import path, include

# This is the main URL router for the whole Django project
urlpatterns = [
    # Django's built-in admin interface (not used for core functionality per the brief)
    path('admin/', admin.site.urls),

    # Routes for the currency conversion REST API
    path('webapps2025/', include('conversion.urls')),

    # Routes for user registration, login, logout
    path('webapps2025/', include('register.urls')),

    # Routes for dashboard, payments, requests, and admin panel
    path('webapps2025/', include('payapp.urls')),
]
