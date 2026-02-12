from django import forms
from .models import Category
from transactions.models import Transaction
from wallets.models import Wallet
from currencies.models import Currency
from datetime import date


class CategoryCreateForm(forms.Form):
    name = forms.CharField(max_length=100)

    transaction_amount = forms.DecimalField(max_digits=20, decimal_places=2)
    transaction_date = forms.DateField(initial=date.today)
    transaction_note = forms.CharField(required=False)


    wallet = forms.ModelChoiceField(
        queryset=Wallet.objects.none(),
        empty_label="Wallet tanlang"
    )

    currency = forms.ModelChoiceField(
        queryset=Currency.objects.all(),
        empty_label="Valyuta tanlang"
    )

    transaction_type = forms.ChoiceField(
        choices=Transaction.TransactionType.choices,
        initial=Transaction.TransactionType.EXPENSE
    )

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        self.fields['wallet'].queryset = Wallet.objects.filter(user=self.user)

    def save(self):
        data = self.cleaned_data

        category = Category.objects.create(
            user=self.user,
            name=data['name']
        )

        wallet = data['wallet']
        currency = data['currency']

        Transaction.objects.create(
            user=self.user,
            transaction_type=data['transaction_type'],
            category=category,
            from_wallet=wallet if data['transaction_type'] == Transaction.TransactionType.EXPENSE else None,
            to_wallet=wallet if data['transaction_type'] == Transaction.TransactionType.INCOME else None,
            amount=data['transaction_amount'],
            date=data['transaction_date'],
            note=data.get('transaction_note', "")
        )

        return category
