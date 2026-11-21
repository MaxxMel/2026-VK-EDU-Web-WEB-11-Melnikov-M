from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils.http import url_has_allowed_host_and_scheme

from .models import Profile


class SafeNextMixin:
    def clean_next(self):
        next_url = self.cleaned_data.get('next', '')
        if next_url and not url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={self.request.get_host()},
            require_https=self.request.is_secure(),
        ):
            raise ValidationError('Некорректный адрес перенаправления.')
        return next_url


class LoginForm(SafeNextMixin, AuthenticationForm):
    next = forms.CharField(required=False, widget=forms.HiddenInput)

    def __init__(self, request=None, *args, **kwargs):
        super().__init__(request=request, *args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'autocomplete': 'username',
        })
        self.fields['password'].widget.attrs.update({
            'class': 'form-control',
            'autocomplete': 'current-password',
        })


class LogoutForm(SafeNextMixin, forms.Form):
    next = forms.CharField(required=False, widget=forms.HiddenInput)

    def __init__(self, *args, request, **kwargs):
        self.request = request
        super().__init__(*args, **kwargs)


class RegisterForm(UserCreationForm):
    email = forms.EmailField(label='Email', required=True)
    first_name = forms.CharField(label='Имя', max_length=150, required=True)

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            Profile.objects.get_or_create(user=user)
        return user

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('Пользователь с таким email уже существует.')
        return email

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class ProfileForm(forms.ModelForm):
    email = forms.EmailField(label='Email', required=True)
    nickname = forms.CharField(label='Имя', max_length=150, required=True)

    class Meta:
        model = Profile
        fields = ('avatar',)
        widgets = {
            'avatar': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/jpeg,image/png,image/webp',
            }),
        }

    def __init__(self, *args, user, **kwargs):
        self.user = user
        profile, _ = Profile.objects.get_or_create(user=user)
        super().__init__(*args, instance=profile, **kwargs)
        self.fields['email'].widget.attrs['class'] = 'form-control'
        self.fields['nickname'].widget.attrs['class'] = 'form-control'
        self.initial.setdefault('email', user.email)
        self.initial.setdefault('nickname', user.first_name)

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.exclude(pk=self.user.pk).filter(
            email__iexact=email
        ).exists():
            raise ValidationError('Этот email уже используется.')
        return email

    def save(self, commit=True):
        profile = super().save(commit=False)
        self.user.email = self.cleaned_data['email']
        self.user.first_name = self.cleaned_data['nickname']
        if commit:
            self.user.save(update_fields=('email', 'first_name'))
            profile.save()
        return profile