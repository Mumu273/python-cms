# views.py
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.contrib import messages
from rest_framework_simplejwt.tokens import RefreshToken
from django.http import JsonResponse
from external.decorator.jwt_decorator import jwt_required


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if not User.objects.filter(username=username).exists():
            messages.error(request, "User does not exist.")
            return redirect('/login/')

        # Authenticate user using Django's authenticate method
        user = authenticate(username=username, password=password)

        if user is None:
            messages.error(request, 'Invalid password')
            return redirect('/login/')

        else:
            login(request, user)
            return redirect('protected_view')

    return render(request, 'login.html')


# def home(request):
#     return render(request, 'home.html')

# views.py

@login_required
def protected_view(request):
    return render(request, 'protected_page.html')


# views.py
def logout_view(request):
    response = redirect('login')  # Or to another page
    response.delete_cookie('access_token')
    return response

