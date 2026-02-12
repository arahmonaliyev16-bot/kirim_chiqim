from django.views import View
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from .forms import TransactionForm
from .models import Transaction
from .services import create_income, create_expense, create_transfer

class TransactionListView(LoginRequiredMixin, View):
    template_name = 'transactions/transaction_list.html'

    def get(self, request):
        transactions = Transaction.objects.filter(user=request.user).order_by('-date', '-created_at')
        return render(request, self.template_name, {'transactions': transactions})


class TransactionCreateView(LoginRequiredMixin, View):
    template_name = 'transactions/transaction_form.html'

    def get(self, request):
        form = TransactionForm(user=request.user)
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = TransactionForm(request.POST, user=request.user)

        if form.is_valid():
            transaction_type = form.cleaned_data['transaction_type']
            category = form.cleaned_data.get('category')
            from_wallet = form.cleaned_data.get('from_wallet')
            to_wallet = form.cleaned_data.get('to_wallet')
            amount = form.cleaned_data['amount']
            date = form.cleaned_data['date']
            note = form.cleaned_data.get('note', '')

            try:
                if transaction_type == 'income':
                    if not to_wallet:
                        raise Exception("Income uchun wallet tanlanishi kerak")
                    create_income(request.user, to_wallet, category, amount, date, note)

                elif transaction_type == 'expense':
                    if not from_wallet:
                        raise Exception("Expense uchun wallet tanlanishi kerak")
                    create_expense(request.user, from_wallet, category, amount, date, note)

                elif transaction_type == 'transfer':
                    if not from_wallet or not to_wallet:
                        raise Exception("Transfer uchun ikkala wallet ham tanlanishi kerak")
                    create_transfer(request.user, from_wallet, to_wallet, amount, date, note)

                messages.success(request, "Transaction muvaffaqiyatli qo‘shildi")
                return redirect('transactions:list')

            except Exception as e:
                form.add_error(None, str(e))

        return render(request, self.template_name, {'form': form})



class TransactionDeleteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        transaction = get_object_or_404(Transaction, id=pk, user=request.user)
        transaction.delete()
        messages.success(request, "Transaction o‘chirildi")
        return redirect('transactions:list')
