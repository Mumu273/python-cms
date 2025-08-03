from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps

def login_required_with_message(view_func):
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, "You need to log in to access this page.")
            return redirect("login_view")  # Change to your login page URL
        return view_func(request, *args, **kwargs)
    return wrapped_view
