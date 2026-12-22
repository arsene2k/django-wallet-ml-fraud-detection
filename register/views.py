
from django.shortcuts import render, redirect

from django.contrib.auth import login
from django.contrib import messages

from django.contrib.auth.views import (
    LoginView,
    LogoutView
)

from django.contrib.admin.views.decorators import (
    staff_member_required
)

from django.urls import reverse_lazy

from conversion.views import convert_currency
from .forms import RegisterForm


def handle_registration(
    request,
    is_admin=False,
    redirect_to='dashboard'
):

    if request.method == 'POST':

        form = RegisterForm(request.POST)

        if form.is_valid():

            user = form.save(commit=False)

            currency = form.cleaned_data['currency']

            try:

                # Convert simulated starting balance
                user.balance = convert_currency(
                    'GBP',
                    currency,
                    750
                )

            except ValueError:

                messages.error(
                    request,
                    "Currency conversion failed."
                )

                return render(
                    request,
                    'register/register.html',
                    {'form': form}
                )

            if is_admin:
                user.is_staff = True

            user.save()

            if not is_admin:
                login(request, user)

            messages.success(
                request,
                "Registration successful."
            )

            return redirect(redirect_to)

    else:

        form = RegisterForm()

    return render(
        request,
        'register/register.html',
        {'form': form}
    )


def register_view(request):

    return handle_registration(request)


@staff_member_required
def register_admin_view(request):

    return handle_registration(
        request,
        is_admin=True,
        redirect_to='admin_panel'
    )


class CustomLoginView(LoginView):

    template_name = 'register/login.html'


class CustomLogoutView(LogoutView):

    next_page = reverse_lazy('login')
