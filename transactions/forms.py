from django import forms
from wallets.models import Wallet
from categories.models import Category
from datetime import date

class TransactionForm(forms.Form):
    TRANSACTION_CHOICES = (
        ("income", "Income"),
        ("expense", "Expense"),
        ("transfer", "Transfer"),
    )

    transaction_type = forms.ChoiceField(choices=TRANSACTION_CHOICES)
    category = forms.ModelChoiceField(queryset=Category.objects.none(), required=False)
    from_wallet = forms.ModelChoiceField(queryset=Wallet.objects.none(), required=False)
    to_wallet = forms.ModelChoiceField(queryset=Wallet.objects.none(), required=False)
    amount = forms.DecimalField(max_digits=20, decimal_places=2)
    date = forms.DateField(initial=date.today)
    note = forms.CharField(widget=forms.Textarea, required=False)

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user')
        super().__init__(*args, **kwargs)

        self.fields['from_wallet'].queryset = Wallet.objects.filter(user=user)
        self.fields['to_wallet'].queryset = Wallet.objects.filter(user=user)

        self.fields['category'].queryset = Category.objects.filter(user=user)

        self.fields['from_wallet'].required = False
        self.fields['to_wallet'].required = False
        self.fields['category'].required = False