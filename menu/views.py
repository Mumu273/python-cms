from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.urls import reverse

from language.models import Language
from project.models import Project
from .models import Menu
from .forms import MenuForm
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
import json

@login_required
def menu_list_view(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    menu_qs = Menu.objects.filter(project=project)
    model_name = "Menu"
    show_trash = request.GET.get('show') == 'trash'
    languages = Language.objects.all()
    if not show_trash:
        menu_qs = menu_qs.filter(is_active=True)
    else:
        menu_qs = menu_qs.filter(is_active=False)
    paginator = Paginator(menu_qs, 10)  # 10 items per page

    page = request.GET.get("page")
    try:
        menu_qs = paginator.page(page)
    except PageNotAnInteger:
        menu_qs = paginator.page(1)
    except EmptyPage:
        menu_qs = paginator.page(paginator.num_pages)

    context = {
        "menus": menu_qs,
        "project": project,
        "show_trash": show_trash,
        "model_name": model_name,
        "languages": languages
    }
    return render(request, "menus/menu_list.html", context)

@login_required
def add_menu_view(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    languages = Language.objects.all()

    if request.method == 'POST':
        meta_tags_to_save = ""
        meta_tags_str = request.POST.get("meta_tags", None)
        if meta_tags_str:
            meta_tags = json.loads(meta_tags_str)
        else:
            meta_tags = []
        for item in meta_tags:
            meta_tags_to_save += f"{item['value']}, "

        request_data = request.POST.copy()
        request_data["meta_tags"] = meta_tags_to_save

        form = MenuForm(request_data, request.FILES)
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
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field} {error}")
            return redirect('menu_list', project_id=project_id)

    # For GET requests, redirect to menu list
    return redirect('menu_list', project_id=project_id, languages=languages)


@login_required
def update_menu_view(request, project_id, menu_id):
    menu = Menu.objects.filter(id=menu_id).first()
    languages = Language.objects.all()
    if not menu:
        messages.error(request, "Menu does not exist.")
    project = Project.objects.filter(id=menu.project.id).first()
    if not project:
        messages.error(request, "Project does not exist.")

    if request.method == 'POST':
        meta_tags_to_save = ""
        meta_tags_str = request.POST.get("meta_tags", None)
        if meta_tags_str:
            meta_tags = json.loads(meta_tags_str)
        else:
            meta_tags = []
        for item in meta_tags:
            meta_tags_to_save += f"{item['value']}, "

        request_data = request.POST.copy()
        request_data["meta_tags"] = meta_tags_to_save

        form = MenuForm(request_data, request.FILES, instance=menu)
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
                error_msg += f"{field} {''.join(errors)}"

            messages.error(request, error_msg)
            return redirect('menu_list', project_id=project.id)
    else:
        form = MenuForm(instance=menu)

    # For GET requests, redirect to menu list
    return render(request, 'partials/modals/update_menu_modal.html', {'form': form, 'project': project, 'menu':menu, 'languages': languages})


@login_required
def delete_menu(request, project_id, menu_id):
    menu = Menu.objects.filter(id=menu_id).first()
    show_trash = request.GET.get('show') == 'trash'
    url = reverse('menu_list', kwargs={'project_id': menu.project.id})
    if not menu:
        messages.error(request, "Menu not found. Try with a valid menu id.")

    if request.method == "POST":
        if show_trash:
            menu.delete()
            messages.success(request, "Menu successfully deleted permanently!")
        else:
            menu.is_active = False
            menu.save()
            messages.success(request, "Menu successfully deleted!")
    return redirect(f"{url}?show=trash")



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



