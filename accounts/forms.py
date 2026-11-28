from django import forms
from django.contrib.auth import authenticate
from .models import User


class LoginForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'input-primary',
            'placeholder': 'name@example.com',
            'autocomplete': 'email'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'input-primary',
            'placeholder': '••••••••',
            'autocomplete': 'current-password'
        })
    )

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        password = cleaned_data.get('password')

        if email and password:
            user = User.objects.filter(email=email).first()
            if not user:
                raise forms.ValidationError('No account found with this email address.')
            if user.is_banned:
                raise forms.ValidationError(f'Your account has been banned: {user.banned_reason or "Policy violation"}')
            auth_user = authenticate(username=user.username, password=password)
            if not auth_user:
                raise forms.ValidationError('Incorrect password. Please try again.')
            cleaned_data['user'] = auth_user
        return cleaned_data


class RegisterForm(forms.Form):
    name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'input-primary',
            'placeholder': 'Full Name'
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'input-primary',
            'placeholder': 'name@example.com'
        })
    )
    password = forms.CharField(
        min_length=6,
        widget=forms.PasswordInput(attrs={
            'class': 'input-primary',
            'placeholder': 'At least 6 characters'
        })
    )
    referral_code = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'input-primary',
            'placeholder': 'Optional Referral Code'
        })
    )

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email


class ForgotPasswordForm(forms.Form):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'input-primary',
            'placeholder': 'Enter your registered email'
        })
    )


class ResetPasswordForm(forms.Form):
    email = forms.EmailField(widget=forms.HiddenInput())
    otp = forms.CharField(
        max_length=10,
        widget=forms.TextInput(attrs={
            'class': 'input-primary text-center tracking-widest text-xl font-bold',
            'placeholder': '6-digit OTP'
        })
    )
    new_password = forms.CharField(
        min_length=6,
        widget=forms.PasswordInput(attrs={
            'class': 'input-primary',
            'placeholder': 'New password (min 6 characters)'
        })
    )
    confirm_password = forms.CharField(
        min_length=6,
        widget=forms.PasswordInput(attrs={
            'class': 'input-primary',
            'placeholder': 'Confirm new password'
        })
    )

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('new_password')
        p2 = cleaned_data.get('confirm_password')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('Passwords do not match.')
        return cleaned_data
