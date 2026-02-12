from django.urls import path
from .views import WalletListView, WalletCreateView, WalletDeleteView, DashboardView

app_name = 'wallets'

urlpatterns = [
    path('', WalletListView.as_view(), name='list'),
    path('create/', WalletCreateView.as_view(), name='create'),
    path('delete/<int:pk>/', WalletDeleteView.as_view(), name='delete'),
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
]