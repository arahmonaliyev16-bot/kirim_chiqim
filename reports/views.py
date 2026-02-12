from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from datetime import date, datetime, timedelta
from .forms import DateRangeForm
from .services import get_daily_summary, get_weekly_summary, get_monthly_summary, get_range_summary
import calendar


class DailyReportView(LoginRequiredMixin, View):
    template_name = 'reports/daily_report.html'

    def get(self, request):
        selected_date_str = request.GET.get('date')
        if selected_date_str:
            selected_date = datetime.strptime(selected_date_str, '%Y-%m-%d').date()
        else:
            selected_date = date.today()

        data = get_daily_summary(user=request.user, date=selected_date)
        return render(request, self.template_name, {
            'report': data,
            'selected_date': selected_date,
            'today': date.today()
        })


class WeeklyReportView(LoginRequiredMixin, View):
    template_name = 'reports/weekly_report.html'

    def get(self, request):
        selected_week_str = request.GET.get('week')
        today = date.today()

        if selected_week_str:
            year, week_num = map(int, selected_week_str.split('-W'))
            start_date = datetime.strptime(f'{year}-W{week_num}-1', "%Y-W%W-%w").date()
        else:
            start_date = today - timedelta(days=today.weekday())

        end_date = start_date + timedelta(days=6)
        week_days = [start_date + timedelta(days=i) for i in range(7)]
        data = get_weekly_summary(user=request.user, date=start_date)

        return render(request, self.template_name, {
            'report': data,
            'week_days': week_days,
            'selected_week': selected_week_str,
            'today': today
        })


class MonthlyReportView(LoginRequiredMixin, View):
    template_name = 'reports/monthly_report.html'

    def get(self, request):
        selected_month_str = request.GET.get('month')
        today = date.today()

        if selected_month_str:
            year, month = map(int, selected_month_str.split('-'))
            start_date = date(year, month, 1)
            end_date = date(year, month, calendar.monthrange(year, month)[1])
        else:
            start_date = today.replace(day=1)
            end_date = today.replace(day=calendar.monthrange(today.year, today.month)[1])

        month_days = [start_date + timedelta(days=i) for i in range((end_date - start_date).days + 1)]
        data = get_monthly_summary(user=request.user, date=start_date)

        return render(request, self.template_name, {
            'report': data,
            'month_days': month_days,
            'selected_month': selected_month_str,
            'today': today
        })


class RangeReportView(LoginRequiredMixin, View):
    template_name = 'reports/range_report.html'

    def get(self, request):
        form = DateRangeForm(request.GET or None)
        report = None

        if form.is_valid() and form.cleaned_data.get('start_date') and form.cleaned_data.get('end_date'):
            report = get_range_summary(
                user=request.user,
                start_date=form.cleaned_data['start_date'],
                end_date=form.cleaned_data['end_date'],
                category_id=form.cleaned_data.get('category_id')
            )

        return render(request, self.template_name, {'form': form, 'report': report})

    def post(self, request):
        form = DateRangeForm(request.POST)
        report = None
        if form.is_valid():
            report = get_range_summary(
                user=request.user,
                start_date=form.cleaned_data['start_date'],
                end_date=form.cleaned_data['end_date'],
                category_id=form.cleaned_data.get('category_id')
            )
        return render(request, self.template_name, {'form': form, 'report': report})
