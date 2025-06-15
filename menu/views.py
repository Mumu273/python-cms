from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from project.models import Project
from .models import Menu
from .forms import MenuForm

# Create your views here.

# @login_required
# def select_project(request, project_id):
#     try:
#         project = Project.objects.get(id=project_id)
#         # Redirect to the menu listing page for the selected project
#         return redirect('menu_list_view', project_id=project.id)
#     except Project.DoesNotExist:
#         # Handle the case where the project does not exist
#         return redirect('project_list')  # redirect to a list of projects or some other page
    


@login_required
def menu_list_view(request, project_id):
   
    project = get_object_or_404(Project, id=project_id)
    menu_qs = Menu.objects.filter(project=project, is_active=True)
    context = {
        "menus": menu_qs,
        "project": project
    }
    return render(request, "menus/menu_list.html", context)

@login_required
def add_menu_view(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    if request.method == 'POST':
        form = MenuForm(request.POST, request.FILES)
        if form.is_valid():
            menu = form.save(commit=False)
            menu.project = project

            try:
                menu.save()
                messages.success(request, "Menu successfully added!")
                return redirect('menu_list', project_id=project_id)
            except ValidationError as e:
                # Add error message and redirect to menu list
                messages.error(request, f"Menu could not be added: Slug already exists. Please use a different title or provide a custom slug.")
                return redirect('menu_list', project_id=project_id)
        else:
            # Form validation errors
            error_msg = "Menu could not be updated."
            for field, errors in form.errors.items():
                error_msg += f" {''.join(errors)}"

            messages.error(request, error_msg)
            return redirect('menu_list', project_id=project_id)

    # For GET requests, redirect to menu list
    return redirect('menu_list', project_id=project_id)


@login_required
def update_menu_view(request, project_id, menu_id):
    menu = Menu.objects.filter(id=menu_id).first()
    if not menu:
        messages.error(request, "Menu does not exist.")
    project = Project.objects.filter(id=menu.project.id).first()
    if not project:
        messages.error(request, "Project does not exist.")

    if request.method == 'POST':
        form = MenuForm(request.POST, request.FILES, instance=menu)
        if form.is_valid():
            menu = form.save(commit=False)
            menu.project = project

            try:
                menu.save()
                messages.success(request, "Menu successfully added!")
                return redirect('menu_list', project_id=project.id)
            except ValidationError as e:
                # Add error message and redirect to menu list
                messages.error(request, f"Menu could not be added: Slug already exists. Please use a different title or provide a custom slug.")
                return redirect('menu_list', project_id=project.id)
        else:
            # Form validation errors
            error_msg = "Menu could not be updated."
            for field, errors in form.errors.items():
                error_msg += f" {''.join(errors)}"

            messages.error(request, error_msg)
            return redirect('menu_list', project_id=project.id)
    else:
        form = MenuForm(instance=menu)

    # For GET requests, redirect to menu list
    return render(request, 'partials/modals/update_menu_modal.html', {'form': form, 'project': project})


@login_required
def delete_menu(request, project_id, menu_id):
    menu = Menu.objects.filter(id=menu_id).first()
    if not menu:
        messages.error(request, "Menu not found. Try with a valid menu id.")

    if request.method == "POST":
        menu.is_active = False
        menu.save()
        messages.success(request, "Menu successfully deleted!")
        return redirect("menu_list", project_id=project_id)
    return render(request, 'menus/delete_menu.html', {"menu": menu, "project_id": project_id})



# @login_required
# def menu_list_view(request, project_id):
#     menu_qs = Menu.objects.filter(project=project_id)
#     context = {"menus": menu_qs}
#     return render(request, "menus/menu_list.html", context)


# @login_required
# def add_menu_view(request, project_id):
#     if request.method == 'POST':
#         form = MenuForm(request.POST, request.FILES)
#         if form.is_valid():
#             form.save()
#             messages.success(request, "Menu successfully added!")
#             return redirect('menu_list')
#         else:
#             messages.error(request, "There was an error with your form. Please check the fields and try again.")
#     return render(request, 'partial/modals/add_menu_modal.html')



