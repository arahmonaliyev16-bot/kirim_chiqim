from django.contrib import admin
from .models import Wallet

@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'name', 'wallet_type', 'currency', 'balance', 'is_default', 'created_at')
    list_filter = ('wallet_type', 'currency', 'is_default')
    search_fields = ('name', 'user__username')

