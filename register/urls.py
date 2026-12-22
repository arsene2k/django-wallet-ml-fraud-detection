from django.urls import path
from .views import register_view, register_admin_view, CustomLoginView, CustomLogoutView

# URL routes for user registration, login, and logout
urlpatterns = [
    # Regular user registration
    path('register/', register_view, name='register'),

    # Admin-only registration route (restricted in views)
    path('register-admin/', register_admin_view, name='register_admin'),  #  admin-only register

    # Custom login view
    path('login/', CustomLoginView.as_view(), name='login'),

    # Custom logout view
    path('logout/', CustomLogoutView.as_view(), name='logout'),
]
