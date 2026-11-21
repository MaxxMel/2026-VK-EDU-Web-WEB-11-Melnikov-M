from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .forms import LoginForm, LogoutForm, ProfileForm, RegisterForm


def login(request):
    initial = {'next': request.GET.get('next', '')}
    form = LoginForm(request, data=request.POST or None, initial=initial)
    if request.method == 'POST' and form.is_valid():
        auth_login(request, form.get_user())
        return redirect(form.cleaned_data['next'] or 'questions:index')
    return render(request, 'core/login.html', {'form': form})


def signup(request):
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        auth_login(request, user)
        return redirect('questions:index')
    return render(request, 'core/signup.html', {'form': form})


@login_required
def profile(request):
    form = ProfileForm(
        request.POST or None,
        request.FILES or None,
        user=request.user,
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Профиль успешно обновлён.')
        return redirect('core:profile')
    return render(request, 'core/profile.html', {'form': form})


@require_POST
def logout(request):
    form = LogoutForm(request.POST, request=request)
    if form.is_valid():
        auth_logout(request)
        return redirect(form.cleaned_data['next'] or 'questions:index')
    return redirect('questions:index')
