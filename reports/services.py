from transactions.models import Transaction
from django.db.models import Sum
from datetime import timedelta

def get_summary(user, start_date=None, end_date=None, category_id=None):
    qs = Transaction.objects.filter(user=user)

    if start_date:
        qs = qs.filter(date__gte=start_date)
    if end_date:
        qs = qs.filter(date__lte=end_date)
    if category_id:
        qs = qs.filter(category_id=category_id)

    income = qs.filter(transaction_type='income').aggregate(total=Sum('amount'))['total'] or 0
    expense = qs.filter(transaction_type='expense').aggregate(total=Sum('amount'))['total'] or 0

    income_by_category = (
        qs.filter(transaction_type='income')
          .values('category__id', 'category__name')
          .annotate(total=Sum('amount'))
    )

    expense_by_category = (
        qs.filter(transaction_type='expense')
          .values('category__id', 'category__name')
          .annotate(total=Sum('amount'))
    )

    return {
        'income': float(income),
        'expense': float(expense),
        'balance': float(income - expense),
        'income_by_category': list(income_by_category),
        'expense_by_category': list(expense_by_category)
    }


def get_daily_summary(user, date, category_id=None):
    return get_summary(user, start_date=date, end_date=date, category_id=category_id)


def get_weekly_summary(user, date, category_id=None):
    start = date - timedelta(days=date.weekday())
    end = start + timedelta(days=6)
    return get_summary(user, start_date=start, end_date=end, category_id=category_id)


def get_monthly_summary(user, date, category_id=None):
    start = date.replace(day=1)
    if date.month == 12:
        end = date.replace(year=date.year+1, month=1, day=1) - timedelta(days=1)
    else:
        end = date.replace(month=date.month+1, day=1) - timedelta(days=1)
    return get_summary(user, start_date=start, end_date=end, category_id=category_id)


def get_range_summary(user, start_date, end_date, category_id=None):
    return get_summary(user, start_date=start_date, end_date=end_date, category_id=category_id)
