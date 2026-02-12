from django import forms
from django.contrib.auth import password_validation
from django.contrib.auth.password_validation import validate_password
from .models import User, VIA_EMAIL, VIA_PHONE

# ========================= SIGN UP =========================
class SignUpForm(forms.ModelForm):
    email_phone_number = forms.CharField(label='Email yoki Telefon', required=True)

    class Meta:
        model = User
        fields = []

    def clean_phone_number(self):
        phone = self.cleaned_data.get("phone_number")
        if not phone:
            raise forms.ValidationError("Telefon raqam kiritilishi kerak")
        return phone

    def clean_email_phone_number(self):
        user_input = self.cleaned_data['email_phone_number'].strip()
        if '@' in user_input:  # Email
            if User.objects.filter(email__iexact=user_input).exists():
                raise forms.ValidationError('Bu email allaqachon mavjud')
        else:  # Phone
            if User.objects.filter(phone_number=user_input).exists():
                raise forms.ValidationError('Bu telefon raqam allaqachon mavjud')
        return user_input

    def save(self, commit=True):
        user_input = self.cleaned_data['email_phone_number']
        if '@' in user_input:
            user = User.objects.create(email=user_input, auth_type=VIA_EMAIL)
        else:
            user = User.objects.create(phone_number=user_input, auth_type=VIA_PHONE)

        # Verification code yaratish
        code = user.generate_code(user.auth_type)
        print("Verification code:", code)
        return user


# ========================= VERIFY CODE =========================
class VerifyCodeForm(forms.Form):
    code = forms.CharField(max_length=4, label="Verification Code")

    def clean_code(self):
        code = self.cleaned_data['code']
        if not code.isdigit() or len(code) != 4:
            raise forms.ValidationError("Kod format noto‘g‘ri")
        return code


# ========================= CHANGE INFO =========================
class UserChangeInfoForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(), required=False)
    confirm_password = forms.CharField(widget=forms.PasswordInput(), required=False)

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'password']

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if username and User.objects.exclude(id=self.instance.id).filter(username=username).exists():
            raise forms.ValidationError("Bu username allaqachon mavjud")
        return username

    def clean(self):
        cleaned_data = super().clean()
        passwd = cleaned_data.get('password')
        conf = cleaned_data.get('confirm_password')
        if passwd and conf and passwd != conf:
            raise forms.ValidationError("Parollar bir-biriga teng emas")
        if passwd:
            validate_password(passwd)
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        passwd = self.cleaned_data.get('password')
        if passwd:
            user.set_password(passwd)
        if commit:
            user.save()
        return user


# ========================= FORGOT PASSWORD =========================
class ForgotPasswordForm(forms.Form):
    email_or_phone = forms.CharField(label="Email yoki Telefon", required=True)


# ========================= RESET PASSWORD =========================
class ResetPasswordForm(forms.Form):
    password = forms.CharField(widget=forms.PasswordInput(), label="Yangi Parol")
    confirm_password = forms.CharField(widget=forms.PasswordInput(), label="Parolni Tasdiqlang")

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data['password'] != cleaned_data['confirm_password']:
            raise forms.ValidationError("Parollar bir-biriga mos emas")
        validate_password(cleaned_data['password'])
        return cleaned_data


# ========================= CHANGE PASSWORD =========================
class ChangePasswordForm(forms.Form):
    old_password = forms.CharField(
        widget=forms.PasswordInput, label="Old Password"
    )
    new_password = forms.CharField(
        widget=forms.PasswordInput, label="New Password",
        help_text=password_validation.password_validators_help_text_html()
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput, label="Confirm New Password"
    )

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_old_password(self):
        old_password = self.cleaned_data.get('old_password')
        if not self.user.check_password(old_password):
            raise forms.ValidationError("Old password noto‘g‘ri")
        return old_password

    def clean(self):
        cleaned_data = super().clean()
        new_password = cleaned_data.get('new_password')
        confirm_password = cleaned_data.get('confirm_password')
        if new_password and confirm_password and new_password != confirm_password:
            raise forms.ValidationError("New password va confirm password mos emas")
        password_validation.validate_password(new_password, self.user)
        return cleaned_data
