from django import forms
from .models import Wallet
from currencies.models import Currency

class WalletForm(forms.ModelForm):
    class Meta:
        model = Wallet
        fields = ['name', 'wallet_type', 'currency', 'balance', 'is_default']
