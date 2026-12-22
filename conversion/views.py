
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from django.http import JsonResponse


# Simulated exchange rates
RATES = {
    'GBP': {
        'GBP': Decimal('1'),
        'USD': Decimal('1.30'),
        'EUR': Decimal('1.10'),
    },
    'USD': {
        'GBP': Decimal('0.77'),
        'USD': Decimal('1'),
        'EUR': Decimal('0.85'),
    },
    'EUR': {
        'GBP': Decimal('0.90'),
        'USD': Decimal('1.10'),
        'EUR': Decimal('1'),
    },
}


def convert_currency(curr1, curr2, amount):
    curr1 = curr1.upper()
    curr2 = curr2.upper()

    if curr1 not in RATES or curr2 not in RATES[curr1]:
        raise ValueError("Unsupported currency")

    try:
        amount = Decimal(str(amount))
    except InvalidOperation:
        raise ValueError("Invalid amount")

    if not amount.is_finite() or amount < 0:
        raise ValueError("Invalid amount")

    rate = RATES[curr1][curr2]

    result = (amount * rate).quantize(
        Decimal('0.01'),
        rounding=ROUND_HALF_UP
    )

    return result


def convert(request, curr1, curr2, amount):
    try:
        result = convert_currency(curr1, curr2, amount)

        return JsonResponse({
            'from_currency': curr1.upper(),
            'to_currency': curr2.upper(),
            'result': float(result)
        })

    except (ValueError, InvalidOperation) as error:
        return JsonResponse({
            'error': str(error)
        }, status=400)
