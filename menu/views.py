from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Menu

# Create your views here.

@login_required
def menu_list_view(request):
    menu_qs = Menu.objects.all()
    context = {"menus": menu_qs}
    return render(request, "menus/menu_list.html", context)
