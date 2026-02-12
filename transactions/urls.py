from django.urls import path
from .views import TransactionListView, TransactionCreateView, TransactionDeleteView

app_name = 'transactions'

urlpatterns = [
    path('', TransactionListView.as_view(), name='list'),
    path('create/', TransactionCreateView.as_view(), name='create'),
    path('delete/<int:pk>/', TransactionDeleteView.as_view(), name='delete'),
]
