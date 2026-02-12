from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from currencies.models import Currency


class Wallet(models.Model):
    class WalletType(models.TextChoices):
        CASH = "cash", "Cash"
        CARD = "card", "Card"
        VISA = "visa", "Visa"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="wallets"
    )
    name = models.CharField(max_length=50)
    wallet_type = models.CharField(max_length=10, choices=WalletType.choices)
    currency = models.ForeignKey(Currency, on_delete=models.PROTECT)
    balance = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def clean(self):
        if self.wallet_type == self.WalletType.VISA and self.currency.code != "USD":
            raise ValidationError("VISA wallet faqat USD bo‘lishi mumkin")

        if self.is_default:
            Wallet.objects.filter(
                user=self.user,
                is_default=True
            ).exclude(id=self.id).update(is_default=False)

    def save(self, *args, **kwargs):
        if not Wallet.objects.filter(user=self.user).exists():
            self.is_default = True

        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user} - {self.name}"
