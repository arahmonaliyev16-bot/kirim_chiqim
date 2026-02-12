from decimal import Decimal
from django.db import transaction as db_transaction
from django.core.exceptions import ValidationError
from transactions.models import Transaction
from currencies.utils import convert_currency

@db_transaction.atomic
def create_income(user, to_wallet, category, amount, date, note=""):
    amount = Decimal(amount)
    to_wallet.balance += amount
    to_wallet.save()
    transaction = Transaction.objects.create(
        user=user,
        transaction_type=Transaction.TransactionType.INCOME,
        to_wallet=to_wallet,
        category=category,
        amount=amount,
        date=date,
        note=note
    )
    return transaction


@db_transaction.atomic
def create_expense(user, from_wallet, category, amount, date, note=""):
    amount = Decimal(amount)
    if from_wallet.balance < amount:
        raise ValidationError("Balans yetarli emas")
    from_wallet.balance -= amount
    from_wallet.save()
    transaction = Transaction.objects.create(
        user=user,
        transaction_type=Transaction.TransactionType.EXPENSE,
        from_wallet=from_wallet,
        category=category,
        amount=amount,
        date=date,
        note=note
    )
    return transaction


@db_transaction.atomic
def create_transfer(user, from_wallet, to_wallet, amount, date, note=""):
    amount = Decimal(amount)

    if not from_wallet or not to_wallet:
        raise ValidationError("Ikkala wallet ham tanlanishi kerak")

    if from_wallet == to_wallet:
        raise ValidationError("Bir xil wallet o‘rtasida transfer qilib bo‘lmaydi")

    if from_wallet.balance < amount:
        raise ValidationError("Balans yetarli emas")


    from_wallet.balance = from_wallet.balance - amount
    from_wallet.save(update_fields=["balance"])


    if from_wallet.currency == to_wallet.currency:
        converted_amount = amount
    else:
        converted_amount = convert_currency(
            amount=amount,
            from_currency=from_wallet.currency,
            to_currency=to_wallet.currency,
            date=date
        )


    to_wallet.balance = to_wallet.balance + converted_amount
    to_wallet.save(update_fields=["balance"])

    return Transaction.objects.create(
        user=user,
        transaction_type=Transaction.TransactionType.TRANSFER,
        from_wallet=from_wallet,
        to_wallet=to_wallet,
        amount=amount,
        date=date,
        note=note
    )
