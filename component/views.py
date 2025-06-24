from django.core.exceptions import ValidationError
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

from project.models import Project
from .models import ComponentMapping
from .forms import ComponentMappingForm
from django.contrib import messages
from external.enums import ComponentEnum

@login_required
def component_mapping_list(request):
    component_mapping_qs = ComponentMapping.objects.filter(is_active=True)
    projects = Project.objects.all()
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
    return render(request, 'partial/modals/component/add_component.html', {"projects": projects})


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
                component.save()
                messages.success(request, "Component successfully added!")
                return redirect('component_mapping_list')
            except ValidationError as e:
                # Add error message and redirect to menu list
                messages.error(request, f"Component could not be added: Slug already exists. Please use a different title or provide a custom slug.")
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

    # For GET requests, redirect to menu list
    return render(request, 'partials/modals/update_component_modal.html', {'form': form, 'component': component})


@login_required
def delete_component(request, component_id):
    component = ComponentMapping.objects.filter(id=component_id).first()
    if not component:
        messages.error(request, "Component not found. Try with a valid project id.")

    if request.method == "POST":
        component.is_active = False
        component.save()
        messages.success(request, "Component successfully deleted!")
        return redirect("component_mapping_list")
    return render(request, 'component/delete_component.html', {"component": component})


