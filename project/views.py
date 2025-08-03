import uuid
import secrets
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse

from external.generator.key_generator import get_keys
from .models import Project, ProjectCategory
from .form import ProjectForm, ProjectCategoryForm
from django.http import HttpResponse, HttpResponseBadRequest
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger


@login_required
def project_category_list(request):
    categories = ProjectCategory.objects.all()
    model_name = "ProjectCategory"
    show_trash = request.GET.get('show') == 'trash'
    if not show_trash:
        categories = categories.filter(is_active=True)
    else:
        categories = categories.filter(is_active=False)
    paginator = Paginator(categories, 10)  # 10 items per page

    page = request.GET.get("page")
    try:
        categories = paginator.page(page)
    except PageNotAnInteger:
        categories = paginator.page(1)
    except EmptyPage:
        categories = paginator.page(paginator.num_pages)
    form = ProjectCategoryForm()
    context = {
        "categories": categories,
        "form": form,
        "show_trash": show_trash,
        "model_name": model_name
    }
    return render(request, "project_category/project_category_list.html", context)


@login_required
def add_project_category(request):
    if request.method == 'POST':

        form = ProjectCategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Project category successfully added!")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{error}")
        return redirect('project_category_list')
    else:
        form = ProjectCategoryForm()
    context = {"form": form}
    return render(request, 'partials/modals/project_category/add_project_category.html', context)


@login_required
def update_project_category(request, category_id):
    category = get_object_or_404(ProjectCategory, id=category_id)

    if request.method == 'POST':
        form = ProjectCategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, "Project category successfully updated!")
            return redirect('project_category_list')
        else:
            messages.error(request, "There was an error with your form. Please check the fields and try again.")
    else:
        form = ProjectForm(instance=category)

    return render(request, 'partials/modals/project_category/update_project_category.html', {'form': form, 'category': category})


@login_required
def delete_project_category(request, category_id):
    category = ProjectCategory.objects.filter(id=category_id).first()
    show_trash = request.GET.get('show') == 'trash'
    url = reverse('project_category_list')
    if not category:
        messages.error(request, "Project category not found. Try with a valid category id.")

    if request.method == "POST":
        if show_trash:
            category.delete()
            messages.success(request, "Project category successfully deleted permanently!")
        else:
            category.is_active = False
            category.save()
            messages.success(request, "Project category successfully deleted temporarily!")
        return redirect(f"{url}?show=trash")
    return render(request, 'project_category/delete_project_category.html', {"category": category, "show_trash": show_trash})


@login_required
def project_list_view(request):
    model_name = "project"
    project_category = ProjectCategory.objects.filter(is_active=True)
    project_qs = Project.objects.all()
    show_trash = request.GET.get('show') == 'trash'
    if not show_trash:
        project_qs = project_qs.filter(is_active=True)
    else:
        project_qs = project_qs.filter(is_active=False)
    paginator = Paginator(project_qs, 12)  # 10 items per page

    page = request.GET.get("page")
    try:
        project_qs = paginator.page(page)
    except PageNotAnInteger:
        project_qs = paginator.page(1)
    except EmptyPage:
        project_qs = paginator.page(paginator.num_pages)
    form = ProjectForm()
    context = {
                "projects": project_qs,
                "form": form,
                "project_category": project_category,
                "show_trash": show_trash,
                "model_name": model_name
              }
    return render(request, "projects/project_list.html", context)
    # return render(request, "dashboard/index.html", context)


@login_required
def add_project(request):
    if request.method == 'POST':

        form = ProjectForm(request.POST, request.FILES)
        if form.is_valid():
            project = form.save()
            # project.api_key = str(uuid.uuid4())
            # project.secret_key = secrets.token_hex(32)
            keys = get_keys()
            project.api_key = keys["api_key"]
            project.secret_key = keys["secret_key"]
            project.save()
            messages.success(request, "Project successfully added!")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{error}")
        return redirect('project_list')
    else:
        form = ProjectForm()
    project_category = ProjectCategory.objects.filter(is_active=True)
    context = {"form": form, "category": project_category}
    return render(request, 'partials/modals/project/add_project.html', context)



@login_required
def update_project(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    project_category = ProjectCategory.objects.filter(is_active=True)

    if request.method == 'POST':
        form = ProjectForm(request.POST, request.FILES, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, "Project successfully updated!")
            return redirect('project_list')
        else:
            messages.error(request, "There was an error with your form. Please check the fields and try again.")
    else:
        form = ProjectForm(instance=project)

    context = {
                'form': form,
                'project': project,
                'project_category': project_category
              }

    return render(request, 'partials/modals/update_project_modal.html', context)


@login_required
def delete_project(request, project_id):
    project = Project.objects.filter(id=project_id).first()
    show_trash = request.GET.get('show') == 'trash'
    url = reverse('project_list')
    if not project:
        messages.error(request, "Project not found. Try with a valid project id.")

    if request.method == "POST":
        if show_trash:
            project.delete()
            messages.success(request, "Project category successfully deleted permanently!")
        else:
            project.is_active = False
            project.save()
            messages.success(request, "Project category successfully deleted temporarily!")
    return redirect(f"{url}?show=trash")

def download_keys(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    if project.api_key == "DEFAULT_KEY" and project.secret_key == "DEFAULT_KEY":
        keys = get_keys()
        project.api_key = keys["api_key"]
        project.secret_key = keys["secret_key"]
        project.save()

    # Prepare file content
    file_content = f"API Key: {project.api_key}\nSecret Key: {project.secret_key}"
    filename = f"{project.full_name.lower().replace(' ', '_')}_credentials.txt"

    # Create response
    response = HttpResponse(file_content, content_type='text/plain')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    return response
