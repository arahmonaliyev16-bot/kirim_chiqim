from django.db import models
from django.db.models import Q, Sum
from django.views import View
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from .models import Wallet
from .forms import WalletForm
from transactions.models import Transaction
from currencies.models import ExchangeRate

# ----------------- Wallet CRUD Views -----------------
class WalletListView(LoginRequiredMixin, View):
    template_name = 'wallets/wallet_list.html'

    def get(self, request):
        wallets = Wallet.objects.filter(user=request.user)
        return render(request, self.template_name, {'wallets': wallets})


class WalletCreateView(LoginRequiredMixin, View):
    template_name = 'wallets/wallet_form.html'

    def get(self, request):
        form = WalletForm()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = WalletForm(request.POST)
        if form.is_valid():
            wallet = form.save(commit=False)
            wallet.user = request.user
            try:
                wallet.save()
                messages.success(request, "Wallet muvaffaqiyatli yaratildi")
                return redirect('wallets:list')
            except Exception as e:
                form.add_error(None, str(e))
        return render(request, self.template_name, {'form': form})


class WalletDeleteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        wallet = get_object_or_404(Wallet, user=request.user, id=pk)
        wallet.delete()
        messages.success(request, "Wallet o‘chirildi")
        return redirect('wallets:list')


# ----------------- Dashboard View -----------------
class DashboardView(LoginRequiredMixin, View):
    template_name = 'wallets/dashboard.html'

    def convert_amount(self, amount, from_currency, to_currency):
        if from_currency == to_currency:
            return amount
        try:
            rate = ExchangeRate.objects.filter(
                from_currency__code=from_currency,
                to_currency__code=to_currency
            ).latest('date')
            return amount * rate.rate
        except ExchangeRate.DoesNotExist:
            return 0

    def get(self, request):
        user = request.user
        wallets = Wallet.objects.filter(user=user)
        total_balance_som = 0
        wallet_data = []

        for wallet in wallets:
            currency_code = wallet.currency.code

            income_sum = Transaction.objects.filter(
                to_wallet=wallet, transaction_type='income'
            ).aggregate(total=Sum('amount'))['total'] or 0

            expense_sum = Transaction.objects.filter(
                from_wallet=wallet, transaction_type='expense'
            ).aggregate(total=Sum('amount'))['total'] or 0

            transfer_in_sum = 0
            transfers_in = Transaction.objects.filter(
                to_wallet=wallet, transaction_type='transfer'
            )
            for t in transfers_in:
                transfer_in_sum += t.amount

            transfer_out_sum = 0
            transfers_out = Transaction.objects.filter(
                from_wallet=wallet, transaction_type='transfer'
            )
            for t in transfers_out:
                transfer_out_sum += t.amount

            real_balance = wallet.balance + income_sum - expense_sum + transfer_in_sum - transfer_out_sum

            if currency_code != 'UZS':
                balance_som = self.convert_amount(real_balance, currency_code, 'UZS')
            else:
                balance_som = real_balance

            total_balance_som += balance_som

            wallet_data.append({
                'id': wallet.id,
                'name': wallet.name,
                'currency': currency_code,
                'balance': real_balance,
                'balance_som': balance_som
            })

        transactions = Transaction.objects.filter(
            Q(from_wallet__user=user) | Q(to_wallet__user=user)
        ).order_by('-created_at')[:15]

        context = {
            'wallet_data': wallet_data,
            'total_balance_som': total_balance_som,
            'transactions': transactions,
        }
        return render(request, self.template_name, context)