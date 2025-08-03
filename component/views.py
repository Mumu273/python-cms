import json

from django.core.exceptions import ValidationError
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.urls import reverse

from project.models import Project
from .models import ComponentMapping
from .forms import ComponentMappingForm
from django.contrib import messages
from external.enums import ComponentEnum
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

@login_required
def component_mapping_list(request):
    component_mapping_qs = ComponentMapping.objects.all()
    projects = Project.objects.all()
    show_trash = request.GET.get('show') == 'trash'
    model_name = "Component"
    if not show_trash:
        component_mapping_qs = component_mapping_qs.filter(is_active=True)
    else:
        component_mapping_qs = component_mapping_qs.filter(is_active=False)
    paginator = Paginator(component_mapping_qs, 3)  # 10 items per page

    page = request.GET.get("page")
    try:
        component_mapping_qs = paginator.page(page)
    except PageNotAnInteger:
        component_mapping_qs = paginator.page(1)
    except EmptyPage:
        component_mapping_qs = paginator.page(paginator.num_pages)
    form = ComponentMappingForm()

    filter_type = request.GET.get("filter")

    if filter_type == "global":
        component_mapping_qs = component_mapping_qs.filter(project__isnull=True)
    elif filter_type == "project":
        component_mapping_qs = component_mapping_qs.filter(project__isnull=False)

    context = {
        "component_mapping": component_mapping_qs,
        "component_name": ComponentEnum.values(),
        "projects": projects,
        "form": form,
        "active_filter": filter_type,
        "show_trash": show_trash,
        "model_name": model_name
    }
    return render(request, 'component/component_mapping.html', context)


@login_required
def add_component_mapping(request):
    print(ComponentEnum.values())
    if request.method == 'POST':
        form = ComponentMappingForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Component mapping successfully added!")
            return redirect('component_mapping_list')
        else:
            messages.error(request, "There was an error with your form. Please check the fields and try again.")
    return render(request, 'partial/modals/component/add_component.html')


@login_required
def update_component_view(request, component_id):
    component = ComponentMapping.objects.filter(id=component_id).first()
    if not component:
        messages.error(request, "Component does not exist.")

    if request.method == 'POST':
        form = ComponentMappingForm(request.POST, request.FILES, instance=component)
        if form.is_valid():
            component = form.save(commit=False)

            try:
                single_json = request.POST.get('component_property_single', '[]')
                group_json = request.POST.get('component_property_group', '[]')

                component.component_property_single = json.loads(single_json) if single_json else []
                component.component_property_group = json.loads(group_json) if group_json else []

                component.save()
                messages.success(request, "Component successfully updated!")
                return redirect('component_mapping_list')
            except (ValueError, TypeError, json.JSONDecodeError) as e:
                messages.error(request, f"Failed to parse component properties: {str(e)}")
                return redirect('component_mapping_list')
        else:
            # Form validation errors
            error_msg = "Component could not be updated."
            for field, errors in form.errors.items():
                error_msg += f" {''.join(errors)}"

            messages.error(request, error_msg)
            return redirect('component_mapping_list')
    else:
        form = ComponentMappingForm(instance=component)
        projects = Project.objects.filter(is_active=True)

    # For GET requests, redirect to menu list
    return render(request, 'partials/modals/update_component_modal.html', {'form': form, 'component': component, "projects": projects})


@login_required
def delete_component(request, component_id):
    component = ComponentMapping.objects.filter(id=component_id).first()
    show_trash = request.GET.get('show') == 'trash'
    url = reverse('component_mapping_list')
    if not component:
        messages.error(request, "Component not found. Try with a valid project id.")

    if request.method == "POST":
        if show_trash:
            component.delete()
            messages.success(request, "Component successfully deleted permanently!")
        else:
            component.is_active = False
            component.save()
            messages.success(request, "Component successfully deleted temporarily!")
    return redirect(f"{url}?show=trash")


