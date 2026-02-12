import re
from datetime import datetime
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.views import View
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse
from .models import User, VIA_EMAIL, VIA_PHONE, NEW, CODE_VERIFIED, DONE, PHOTO_DONE
from .forms import (
    SignUpForm,
    VerifyCodeForm,
    UserChangeInfoForm,
    ForgotPasswordForm,
    ResetPasswordForm, ChangePasswordForm
)


# ================= SignUp View =================
class SignUpView(View):
    template_name = "accounts/signup.html"

    def get(self, request):
        form = SignUpForm()
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = SignUpForm(request.POST)
        if form.is_valid():

            user_input = form.cleaned_data.get("email_phone_number", "").strip()

            if '@' not in user_input:
                pattern = r'^\+998\(\d{2}\)\d{7}$'
                if not re.match(pattern, user_input):
                    messages.error(request, "Telefon raqam noto‘g‘ri formatda! +998(XX)XXXXXXX")
                    return render(request, self.template_name, {"form": form})

                if User.objects.filter(phone_number=user_input).exists():
                    messages.error(request, "Bu telefon raqam bilan allaqachon ro‘yxatdan o‘tgan")
                    return render(request, self.template_name, {"form": form})

            user = form.save(commit=False)
            user.auth_status = NEW
            user.save()

            login(request, user)

            user.generate_code(user.auth_type)

            messages.success(request, "Sizga tasdiqlash kodi yuborildi")
            return redirect(reverse("accounts:verify_code"))

        return render(request, self.template_name, {"form": form})


# ========================= VERIFY CODE =========================
class VerifyCodeView(View):
    template_name = "accounts/verify_code.html"

    def get(self, request):
        form = VerifyCodeForm()
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = VerifyCodeForm(request.POST)
        user = request.user

        if not user.is_authenticated:
            messages.error(request, "Avval ro‘yxatdan o‘tishingiz kerak")
            return redirect("accounts:signup")

        if form.is_valid():
            code = form.cleaned_data['code']
            verify = user.verify_codes.filter(
                code=code, confirmed=False, expiration_time__gte=datetime.now()
            )
            if not verify.exists():
                messages.error(request, "Kod eskirgan yoki xato")
                return render(request, self.template_name, {"form": form})


            verify.update(confirmed=True)
            if user.auth_status == NEW:
                user.auth_status = CODE_VERIFIED
                user.save()

            messages.success(request, "Kod tasdiqlandi")
            return redirect(reverse("wallets:dashboard"))

        return render(request, self.template_name, {"form": form})



# ========================= RESEND CODE =========================
class ResendCodeView(LoginRequiredMixin, View):
    template_name = "accounts/resend_code.html"

    def get(self, request):
        user = request.user
        verify = user.verify_codes.filter(confirmed=False, expiration_time__gte=datetime.now())
        if verify.exists():
            messages.error(request, "Sizda active code bor")
            return redirect(reverse("accounts:verify_code"))
        if user.auth_status in (CODE_VERIFIED, DONE, PHOTO_DONE):
            messages.error(request, "Code allaqachon tasdiqlangan")
            return redirect(reverse("wallets:dashboard"))
        code = user.generate_code(VIA_EMAIL if user.auth_type == VIA_EMAIL else VIA_PHONE)
        print("Verification code:", code)
        messages.success(request, "Code yuborildi")
        return redirect(reverse("accounts:verify_code"))


# ========================= USER CHANGE INFO =========================
class UserChangeView(LoginRequiredMixin, View):
    template_name = "accounts/change_info.html"

    def get(self, request):
        form = UserChangeInfoForm(instance=request.user)
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = UserChangeInfoForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Maʼlumotlaringiz yangilandi")
            return redirect(reverse("accounts:profile"))
        return render(request, self.template_name, {"form": form})


# ========================= LOGIN =========================
class LoginView(View):
    template_name = "accounts/login.html"

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        userinput = request.POST.get("userinput")
        password = request.POST.get("password")
        user = None


        if '@' in userinput:
            user = User.objects.filter(email__iexact=userinput).first()
        elif userinput.isdigit():
            user = User.objects.filter(phone_number=userinput).first()
        else:
            user = User.objects.filter(username__iexact=userinput).first()

        if not user:
            messages.error(request, "Foydalanuvchi topilmadi")
            return render(request, self.template_name)

        user_auth = authenticate(username=user.username, password=password)
        if not user_auth:
            messages.error(request, "Username yoki parol xato")
            return render(request, self.template_name)

        if user.auth_status not in [NEW, CODE_VERIFIED]:
            messages.error(request, "Siz hali to‘liq ro‘yxatdan o‘tmagansiz")
            return render(request, self.template_name)

        login(request, user_auth)
        return redirect(reverse("wallets:dashboard"))


# ========================= LOGOUT =========================
class LogOutView(LoginRequiredMixin, View):
    def get(self, request):
        logout(request)
        messages.success(request, "Logout qilindi")
        return redirect(reverse("accounts:login"))


# ========================= FORGOT PASSWORD =========================
class ForgotPasswordView(View):
    template_name = "accounts/forgot_password.html"

    def get(self, request):
        form = ForgotPasswordForm()
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            value = form.cleaned_data['email_or_phone']
            user = User.objects.filter(email__iexact=value).first() or User.objects.filter(phone_number=value).first()
            if not user:
                messages.error(request, "Foydalanuvchi topilmadi")
                return render(request, self.template_name, {"form": form})

            if user.auth_status in [CODE_VERIFIED, DONE, PHOTO_DONE]:
                messages.success(request, "Siz kodni allaqachon tasdiqlab bo‘lgansiz")
                return redirect(reverse("accounts:login"))

            code = user.generate_code(VIA_EMAIL if '@' in value else VIA_PHONE)
            print("Verification code:", code)
            messages.success(request, "Tasdiqlash kodi yuborildi")
            return redirect(reverse("accounts:verify_code"))

        return render(request, self.template_name, {"form": form})


# ========================= RESET PASSWORD =========================
class ResetPasswordView(LoginRequiredMixin, View):
    template_name = "accounts/reset_password.html"

    def get(self, request):
        form = ResetPasswordForm()
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = ResetPasswordForm(request.POST)
        if form.is_valid():
            request.user.set_password(form.cleaned_data['password'])
            request.user.save()
            messages.success(request, "Parolingiz muvaffaqiyatli o'zgartirildi")
            return redirect(reverse("accounts:login"))
        return render(request, self.template_name, {"form": form})


# ========================= CHANGE PASSWORD =========================
class ChangePasswordView(LoginRequiredMixin, View):
    template_name = "accounts/change_password.html"

    def get(self, request):
        form = ChangePasswordForm(user=request.user)
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = ChangePasswordForm(user=request.user, data=request.POST)
        if form.is_valid():
            request.user.set_password(form.cleaned_data['new_password'])
            request.user.save()
            messages.success(request, "Parolingiz muvaffaqiyatli o'zgartirildi")
            return redirect(reverse("accounts:profile"))
        return render(request, self.template_name, {"form": form})


# ========================= PROFILE =========================
class ProfileView(LoginRequiredMixin, View):
    template_name = "accounts/profile.html"

    def get(self, request):
        return render(request, self.template_name, {"user": request.user})




