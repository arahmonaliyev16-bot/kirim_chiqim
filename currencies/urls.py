from django.urls import path
from .views import CurrencyListCreateView, ExchangeRateListView, set_language

app_name = 'currencies'

urlpatterns = [
    path('', CurrencyListCreateView.as_view(), name='currency_list'),
    path('exchange-rates/', ExchangeRateListView.as_view(), name='exchange_rate_list'),
    path('set-language/', set_language, name='set_language'),
]
