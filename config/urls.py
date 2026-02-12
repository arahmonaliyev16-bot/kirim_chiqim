from django.conf.urls.i18n import i18n_patterns
from django.contrib import admin
from django.shortcuts import redirect
from django.urls import path, include


urlpatterns = [
    path('i18n/', include('django.conf.urls.i18n')),
]

urlpatterns  += i18n_patterns(
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('wallets/', include('wallets.urls', namespace='wallets')),
    path('categories/', include('categories.urls', namespace='categories')),
    path('currencies/', include('currencies.urls')),
    path('transactions/', include('transactions.urls', namespace='transactions')),
    path('reports/', include('reports.urls', namespace='reports')),

    path('', lambda request: redirect('accounts:signup'), name='root_redirect'),

)
