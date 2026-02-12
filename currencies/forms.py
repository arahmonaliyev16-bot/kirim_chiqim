from django import forms
from .models import Currency, ExchangeRate
from decimal import Decimal
from django.core.exceptions import ValidationError

class CurrencyForm(forms.ModelForm):
    class Meta:
        model = Currency
        fields = ['code', 'name', 'symbol']

    def clean_code(self):
        code = self.cleaned_data['code'].upper()
        if code not in {"UZS", "USD", "EUR"}:
            raise forms.ValidationError("Bunday valyuta yo‘q, faqat ruxsat etilgan valyutani kiriting")
        return code

    def clean(self):
        cleaned_data = super().clean()
        code = cleaned_data.get("code")
        symbol = cleaned_data.get("symbol")
        if code and symbol:
            expected_symbol = {"UZS": "so'm", "USD": "$", "EUR": "€"}[code]
            if symbol.replace("ʼ","'") != expected_symbol.replace("ʼ","'"):
                raise forms.ValidationError({"symbol": "Bunday valyuta yo‘q, faqat ruxsat etilgan valyutani kiriting"})
        return cleaned_data


class ExchangeRateForm(forms.ModelForm):
    class Meta:
        model = ExchangeRate
        fields = ['from_currency', 'to_currency', 'rate', 'date']

    def clean_rate(self):
        rate = self.cleaned_data['rate']
        if rate <= Decimal('0'):
            raise forms.ValidationError("Rate 0 dan katta bo‘lishi kerak")
        return rate
