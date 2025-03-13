from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from project.models import Project
from .models import Menu

# Create your views here.

def select_project(request, project_id):
    try:
        project = Project.objects.get(id=project_id)
        # Redirect to the menu listing page for the selected project
        return redirect('menu_list_view', project_id=project.id)
    except Project.DoesNotExist:
        # Handle the case where the project does not exist
        return redirect('project_list')  # redirect to a list of projects or some other page

@login_required
def menu_list_view(request, project_id):
    menu_qs = Menu.objects.filter(project=project_id)
    context = {"menus": menu_qs}
    return render(request, "menus/menu_list.html", context)


# from django.contrib.auth.decorators import login_required
# from django.shortcuts import render, redirect, get_object_or_404
# from django.contrib import messages

# from project.models import Project
# from .models import Menu

# @login_required
# def select_project(request, project_id):
#     try:
#         project = Project.objects.get(id=project_id)
#         # Redirect to the menu listing page for the selected project
#         return redirect('menu_list', project_id=project.id)
#     except Project.DoesNotExist:
#         messages.error(request, "Project does not exist.")
#         return redirect('project_list')  # redirect to a list of projects

# @login_required
# def menu_list_view(request, project_id):
#     project = get_object_or_404(Project, id=project_id)
#     menu_qs = Menu.objects.filter(project=project)
#     context = {
#         "menus": menu_qs,
#         "project": project
#     }
#     return render(request, "menus/menu_list.html", context)
