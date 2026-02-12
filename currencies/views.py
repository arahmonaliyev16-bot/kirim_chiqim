from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from .models import Currency, ExchangeRate
from .forms import CurrencyForm, ExchangeRateForm


class AdminRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_superuser


# Currencies
class CurrencyListCreateView(LoginRequiredMixin, View):
    template_name = 'currencies/currency_list_create.html'

    def get(self, request):
        currencies = Currency.objects.all()
        form = CurrencyForm() if request.user.is_superuser else None
        return render(request, self.template_name, {
            'currencies': currencies,
            'form': form,
            'is_admin': request.user.is_superuser
        })

    def post(self, request):
        if not request.user.is_superuser:
            return redirect(reverse("currencies:currency_list"))

        form = CurrencyForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect(reverse("currencies:currency_list"))
        currencies = Currency.objects.all()
        return render(request, self.template_name, {
            'currencies': currencies,
            'form': form,
            'is_admin': True
        })


#Exchange Rate
class ExchangeRateListView(LoginRequiredMixin, View):
    template_name = 'currencies/exchange_rate_list.html'

    def get(self, request):
        rates = ExchangeRate.objects.all().order_by('-date')
        is_admin = request.user.is_superuser
        form = ExchangeRateForm() if is_admin else None

        return render(request, self.template_name, {
            'rates': rates,
            'form': form,
            'is_admin': is_admin
        })

    def post(self, request):
        if not request.user.is_superuser:
            return redirect(reverse('currencies:exchange_rate_list'))

        form = ExchangeRateForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect(reverse('currencies:exchange_rate_list'))

        rates = ExchangeRate.objects.all().order_by('-date')
        return render(request, self.template_name, {
            'rates': rates,
            'form': form,
            'is_admin': True
        })


from django.shortcuts import redirect

def set_language(request):
    lang = request.GET.get('lang', 'UZ')
    if lang in ['UZ', 'RU', 'EN']:
        request.session['language'] = lang
    return redirect(request.META.get('HTTP_REFERER', '/'))
