from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from wallets.models import Wallet
from categories.models import Category


class Transaction(models.Model):
    class TransactionType(models.TextChoices):
        INCOME = "income", "Income"
        EXPENSE = "expense", "Expense"
        TRANSFER = "transfer", "Transfer"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="transactions"
    )
    transaction_type = models.CharField(
        max_length=10,
        choices=TransactionType.choices
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    from_wallet = models.ForeignKey(
        Wallet,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="outgoing_transactions"
    )
    to_wallet = models.ForeignKey(
        Wallet,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="incoming_transactions"
    )
    amount = models.DecimalField(max_digits=20, decimal_places=2)
    date = models.DateField()
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        if self.transaction_type == self.TransactionType.INCOME:
            if not self.to_wallet or self.from_wallet:
                raise ValidationError("Income uchun faqat to_wallet bo‘lishi kerak")

        if self.transaction_type == self.TransactionType.EXPENSE:
            if not self.from_wallet or self.to_wallet:
                raise ValidationError("Expense uchun faqat from_wallet bo‘lishi kerak")

        if self.transaction_type == self.TransactionType.TRANSFER:
            if not self.from_wallet or not self.to_wallet:
                raise ValidationError("Transfer uchun ikkala wallet ham kerak")
            if self.from_wallet == self.to_wallet:
                raise ValidationError("Bir xil walletga transfer qilib bo‘lmaydi")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user} - {self.transaction_type} - {self.amount}"
