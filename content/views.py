import os
import uuid

from django.core.files.uploadedfile import InMemoryUploadedFile
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse

from core import settings
from menu.models import Menu
from .models import ContentData
from django.contrib.auth.decorators import login_required
from component.models import ComponentMapping
from content.forms import generate_dynamic_form, ContentDataForm
from django.contrib import messages
from django.template.loader import render_to_string
from django import forms
import json
from external.generator.field_generator import generate_dynamic_form
from external.get_content_dict import get_content_value


# @login_required
# def add_content_page(request, menu_id):
#     menu = get_object_or_404(Menu, id=menu_id)
#     components = ComponentMapping.objects.all()
#
#     return render(request, 'partials/modals/content/add_content.html', {
#         'menu': menu,
#         'components': components
#     })


@login_required
def add_content_data(request, menu_id):
    menu = get_object_or_404(Menu, id=menu_id)
    component = ComponentMapping.objects.filter(is_active=True)
    if request.method == 'POST':
        component_id = request.GET.get("component_id") or request.POST.get("component_id")
        component = component.filter(id=component_id).first()

        DynamicFormClassSingle = DynamicFormClassGroup = None
        form_single = form_group = None

        # Generate form classes
        if component.component_property_single:
            DynamicFormClassSingle = generate_dynamic_form(component_property=component.component_property_single)

        if component.component_property_group:
            DynamicFormClassGroup = generate_dynamic_form(component_property=component.component_property_group)

        if request.method == "POST":
            post_single = {}
            post_group = {}
            files_single = {}
            files_group = {}
            group_list = []
            valid_group = True

            for key in request.POST:
                if key.startswith("group__"):
                    values = request.POST.getlist(key)
                    post_group[key.replace("group__", "")] = values
                else:
                    post_single[key] = request.POST[key]

            for key in request.FILES:
                if key.startswith("group__"):
                    files = request.FILES.getlist(key)
                    files_group[key.replace("group__", "")] = files
                else:
                    files_single[key] = request.FILES[key]

            if DynamicFormClassSingle:
                form_single = DynamicFormClassSingle(request.POST, files_single)
            if DynamicFormClassGroup:
                if len(post_group) != 0 and len(files_group) != 0:
                    first_key = next(iter(post_group))
                    first_value = post_group[first_key]

                    for i in range(0,len(first_value)):
                        data = {
                            **{k: v[i] for k, v in post_group.items()},
                            **{k: v[i] for k, v in files_group.items()}
                        }
                        form_group = DynamicFormClassGroup(request.POST, data)
                        valid_group = form_group.is_valid()
                        if valid_group:
                            group_list.append(data)
                    form_group.cleaned_data = group_list
            valid_single = form_single.is_valid() if form_single else True

            if valid_single and valid_group:
                content_data_single = {}
                content_data_group_list = []

                if form_single:
                    for key, value in form_single.cleaned_data.items():
                        content_data_single[key] = get_content_value(request, value)

                if form_group:
                    for item in form_group.cleaned_data:
                        content_data_group = {}
                        for key, value in item.items():
                            content_data_group[key] = get_content_value(request, value)
                        content_data_group_list.append(content_data_group)
                try:
                    content, created = ContentData.objects.update_or_create(
                        menu=menu,
                        component=component,
                        is_active = True,
                        defaults={
                            "data_single": content_data_single or None,
                            "data_group": content_data_group_list or None,
                        }
                    )
                    messages.success(request, f"Content added successfully for {component.component_name}!")
                    return redirect('content_data_list', menu_id=menu.id)
                except Exception as e:
                    messages.error(request, f"Error saving content: {str(e)}")
            else:
                # Handle individual form errors
                for form in [form_single, form_group]:
                    if form:
                        for field, errors in form.errors.items():
                            for error in errors:
                                messages.error(request, f"{field}: {error}")

        else:
            # Initialize empty forms on GET
            if DynamicFormClassSingle:
                form_single = DynamicFormClassSingle()
            if DynamicFormClassGroup:
                form_group = DynamicFormClassGroup()
        return render(request, 'partials/modals/content/add_content.html', {
            'form_single': form_single,
            'form_group': form_group,
            'component': component,
            'menu': menu,
        })
    return render(request, 'partials/modals/content/add_content.html',
                  {'menu': menu, 'components': component})


@login_required
def update_content_data(request, content_id):
    content_data = get_object_or_404(ContentData, id=content_id)
    component = content_data.component
    menu = content_data.menu

    if request.method == "POST":
        DynamicFormClass = generate_dynamic_form(component)
        form = DynamicFormClass(request.POST, request.FILES)

        if form.is_valid():
            cleaned_data = form.cleaned_data
            data_to_store = {}

            for key, value in cleaned_data.items():
                if isinstance(value, InMemoryUploadedFile):
                    file_obj = value
                    file_name = f"{uuid.uuid4()}_{file_obj.name}"
                    file_path = os.path.join("uploads", "content_data", file_name)

                    full_path = os.path.join(settings.MEDIA_ROOT, file_path)
                    os.makedirs(os.path.dirname(full_path), exist_ok=True)

                    with open(full_path, 'wb+') as destination:
                        for chunk in file_obj.chunks():
                            destination.write(chunk)

                    # Save full URL path to the file
                    data_to_store[key] = request.build_absolute_uri(settings.MEDIA_URL + file_path)
                else:
                    data_to_store[key] = value

            try:
                content_data.data = data_to_store
                content_data.save()
                messages.success(request, f"Content updated successfully for {component.component_name}!")
                return redirect('content_data_list', menu_id=menu.id)
            except Exception as e:
                messages.error(request, f"Error updating content: {str(e)}")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")

    else:
        # Generate the form with initial data from content_data.data
        DynamicFormClass = generate_dynamic_form(component, initial_data=content_data.data)
        form = DynamicFormClass()

    return render(request, 'partials/modals/update_content_modal.html', {
        'form': form,
        'menu': menu,
        'component': component,
        'content_data': content_data,
    })



@login_required
def content_data_list(request, menu_id):
    menu_obj = get_object_or_404(Menu, id=menu_id)
    content_qs = ContentData.objects.filter(menu=menu_id, is_active=True)

    # Get all available components for the dropdown
    components = ComponentMapping.objects.all().order_by('component_name')

    context = {
        "menu": menu_obj,
        "contents": content_qs,
        "components": components
    }
    return render(request, "content/page_content_list.html", context)


@login_required
def get_component_form(request, component_id):
    """AJAX endpoint to return form fields for a selected component (single + group sections)"""
    try:
        component = get_object_or_404(ComponentMapping, id=component_id)

        form_single = form_group = None
        form_html = ""

        # Generate forms if properties exist
        if component.component_property_single:
            DynamicFormSingle = generate_dynamic_form(component_property=component.component_property_single)
            form_single = DynamicFormSingle()

        if component.component_property_group:
            DynamicFormGroup = generate_dynamic_form(component_property=component.component_property_group)
            form_group = DynamicFormGroup()

        # ----- SINGLE CONTENT SECTION -----
        if form_single:
            form_html += '<div class="mb-4 p-3 border rounded">'
            form_html += '<h6 class="text-primary">Single Content</h6>'
            for field_name, field in form_single.fields.items():
                field.widget.attrs.update({'class': 'form-control'})
                form_html += f'<div class="mb-3">'
                form_html += f'<label for="{field_name}" class="form-label">{field.label}</label>'
                form_html += field.widget.render(field_name, None)
                form_html += '</div>'
            form_html += '</div>'

        # ----- GROUP CONTENT SECTION -----
        if form_group:
            form_html += '<div class="mb-4 p-3 border rounded">'
            form_html += '<h6 class="text-success">Group Content</h6>'

            # Start of dynamic section
            form_html += '<div id="groupContentSection">'

            # One .group-wrapper block to duplicate (matching JavaScript expectations)
            form_html += '<div class="group-wrapper mb-3 border p-3 rounded">'
            for field_name, field in form_group.fields.items():
                field.widget.attrs.update({'class': 'form-control'})
                # Adjust name to use array notation for multiple sets
                array_field_name = f"group__{field_name}"
                form_html += f'<div class="mb-3">'
                form_html += f'<label for="{field_name}" class="form-label">{field.label}</label>'
                form_html += field.widget.render(array_field_name, None)
                form_html += '</div>'

            # Add remove button for group items
            form_html += '<button type="button" class="btn btn-sm btn-danger remove-group-btn mt-2">'
            form_html += '<i class="fas fa-trash me-1"></i>Remove Group'
            form_html += '</button>'

            form_html += '</div>'  # End .group-wrapper

            form_html += '</div>'  # End #groupContentSection

            # Add Group Content Button with custom styling
            form_html += """
                <button type="button" class="btn btn-sm" id="addGroupContentBtn" style="background-color: #003366; color: white">
                    <i class="fas fa-plus-circle me-1"></i>Add Group Content
                </button>
            """

            form_html += '</div>'  # End outer group-content container

        # Return success JSON
        return JsonResponse({
            'success': True,
            'html': form_html,
            'component_name': component.component_name,
            'fields_count': (
                                len(form_single.fields) if form_single else 0
                            ) + (
                                len(form_group.fields) if form_group else 0
                            )
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f"Error fetching component form: {str(e)}"
        })

@login_required
def delete_content(request, content_id):
    content = ContentData.objects.filter(id=content_id).first()
    if not content:
        messages.error(request, "Content not found. Try with a valid project id.")

    if request.method == "POST":
        content.is_active = False
        content.save()
        messages.success(request, "Content successfully deleted!")
        return redirect("content_data_list", menu_id=content.menu.id)
    return render(request, 'partials/modals/content/delete_content.html', {"content": content})

