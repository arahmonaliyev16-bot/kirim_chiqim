from django.urls import path
from .views import DailyReportView, WeeklyReportView, MonthlyReportView, RangeReportView

app_name = 'reports'

urlpatterns = [
    path('daily/', DailyReportView.as_view(), name='daily'),
    path('weekly/', WeeklyReportView.as_view(), name='weekly'),
    path('monthly/', MonthlyReportView.as_view(), name='monthly'),
    path('range/', RangeReportView.as_view(), name='range'),
]
