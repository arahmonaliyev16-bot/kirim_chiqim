from decimal import Decimal
from django.utils.timezone import now
from django.core.exceptions import ValidationError
from .models import ExchangeRate
from django.apps import AppConfig
from django.db.utils import IntegrityError
from datetime import date

def convert_currency(amount, from_currency, to_currency, date=None):
    if from_currency == to_currency:
        return amount


    rate = ExchangeRate.objects.filter(
        from_currency=from_currency,
        to_currency=to_currency
    ).order_by('-date').first()

    if rate:
        return amount * rate.rate


    reverse_rate = ExchangeRate.objects.filter(
        from_currency=to_currency,
        to_currency=from_currency
    ).order_by('-date').first()

    if reverse_rate:
        return amount / reverse_rate.rate


    raise ValidationError(
        f"{from_currency.code} va {to_currency.code} o‘rtasida kurs topilmadi"
    )


class CurrenciesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'currencies'

    def ready(self):
        from .models import Currency, ExchangeRate
        try:
            usd = Currency.objects.get_or_create(code='USD', defaults={'symbol': '$', 'name': 'US Dollar'})[0]
            uzs = Currency.objects.get_or_create(code='UZS', defaults={'symbol': "so'm", 'name': 'Uzbekistani Som'})[0]
            eur = Currency.objects.get_or_create(code='EUR', defaults={'symbol': "€", 'name': 'Euro'})[0]

            ExchangeRate.objects.get_or_create(from_currency=usd, to_currency=uzs, date=date.today(),defaults={'rate': 12000})
            ExchangeRate.objects.get_or_create(from_currency=usd, to_currency=eur, date=date.today(),defaults={'rate': 0.92})
            ExchangeRate.objects.get_or_create(from_currency=eur, to_currency=uzs, date=date.today(),defaults={'rate': 13000})

        except IntegrityError:
            pass

