from django import forms
from datetime import date

class DateRangeForm(forms.Form):
    start_date = forms.DateField(required=True, widget=forms.DateInput(attrs={'type':'date'}))
    end_date = forms.DateField(required=True, widget=forms.DateInput(attrs={'type':'date'}))
    category_id = forms.IntegerField(required=False)
