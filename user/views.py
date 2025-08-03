from django.shortcuts import render, redirect
from .forms import CustomUserCreationForm
from django.contrib.auth.decorators import login_required

@login_required
def create_user(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)

            if not user.username:
                user.username = user.email

            password = form.cleaned_data.get('password')
            user.set_password(password)

            user.is_active = True
            user.is_staff = True

            user.save()
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'user/create_user.html', {'form': form})