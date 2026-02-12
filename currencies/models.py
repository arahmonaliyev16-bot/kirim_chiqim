from django.db import models
from django.core.exceptions import ValidationError


ALLOWED_CURRENCIES = {
    "UZS": {"symbol": "so'm"},
    "USD": {"symbol": "$"},
    "EUR": {"symbol": "€"},
}


class Currency(models.Model):
    code = models.CharField(max_length=3, unique=True)
    name = models.CharField(max_length=50, blank=True, null=True)
    symbol = models.CharField(max_length=10)


    def clean(self):
        self.code = self.code.upper()

        if self.code not in ALLOWED_CURRENCIES:
            raise ValidationError({
                "code": "Bunday valyuta yo‘q, faqat valyuta kiriting"
            })

        expected_symbol = ALLOWED_CURRENCIES[self.code]['symbol']

        symbol_input = (self.symbol or "").replace("ʼ", "'")
        expected_symbol = expected_symbol.replace("ʼ", "'")

        if symbol_input != expected_symbol:
            raise ValidationError({
                "symbol": "Bunday valyuta yo‘q, faqat valyuta kiriting"
            })


    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.code


class ExchangeRate(models.Model):
    from_currency = models.ForeignKey(
        'Currency',
        on_delete=models.CASCADE,
        related_name='exchange_rates_from'
    )
    to_currency = models.ForeignKey(
        'Currency',
        on_delete=models.CASCADE,
        related_name='exchange_rates_to'
    )
    date = models.DateField()
    rate = models.DecimalField(max_digits=20, decimal_places=6)

    class Meta:
        verbose_name = "Exchange Rate"
        verbose_name_plural = "Exchange Rates"

    def __str__(self):
        return f"{self.from_currency} → {self.to_currency} | {self.date} = {self.rate}"

