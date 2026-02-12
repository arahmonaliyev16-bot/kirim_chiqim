from django.urls import path
from .views import (
    SignUpView,
    LoginView,
    LogOutView,
    ProfileView,
    UserChangeView,
    VerifyCodeView,
    ResendCodeView,
    ForgotPasswordView,
    ResetPasswordView,
    ChangePasswordView
)


app_name = 'accounts'

urlpatterns = [
    path('signup/', SignUpView.as_view(), name='signup'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogOutView.as_view(), name='logout'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('change-info/', UserChangeView.as_view(), name='change_info'),
    path('change-password/', ChangePasswordView.as_view(), name='change_password'),
    path('verify-code/', VerifyCodeView.as_view(), name='verify_code'),
    path('resend-code/', ResendCodeView.as_view(), name='resend_code'),
    path('forgot-password/', ForgotPasswordView.as_view(), name='forgot_password'),
    path('reset-password/', ResetPasswordView.as_view(), name='reset_password'),
]
