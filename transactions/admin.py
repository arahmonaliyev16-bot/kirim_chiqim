from django.contrib import admin
from .models import Transaction

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'transaction_type', 'amount', 'date', 'from_wallet', 'to_wallet', 'category')
    list_filter = ('transaction_type', 'date', 'category')
    search_fields = ('user__username', 'note')
