from django.contrib.auth import login as auth_login
from django.shortcuts import redirect, render

from .forms import LoginForm, RegisterForm
from .models import Profile


def login(request):
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        auth_login(request, form.user)
        return redirect('questions:index')
    return render(request, 'core/login.html', {'form': form})


def signup(request):
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        Profile.objects.create(user=user)
        auth_login(request, user)
        return redirect('questions:index')
    return render(request, 'core/signup.html', {'form': form})


def profile(request):
    return render(request, 'core/profile.html')
