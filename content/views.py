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


@login_required
def add_content_data(request, menu_id, component_id):
    component = get_object_or_404(ComponentMapping, id=component_id)
    menu = get_object_or_404(Menu, id=menu_id)

    # Use your existing dynamic form generator
    DynamicFormClass = generate_dynamic_form(component)

    if request.method == "POST":
        form = DynamicFormClass(request.POST, request.FILES)
        if form.is_valid():
            cleaned_data = form.cleaned_data
            data_to_store = {}

            for key, value in cleaned_data.items():
                if isinstance(value, InMemoryUploadedFile):
                    # Save the file manually and store the path
                    file_obj = value
                    file_name = f"{uuid.uuid4()}_{file_obj.name}"
                    file_path = os.path.join("uploads", "content_data", file_name)

                    # Save to media directory
                    full_path = os.path.join(settings.MEDIA_ROOT, file_path)
                    os.makedirs(os.path.dirname(full_path), exist_ok=True)

                    with open(full_path, 'wb+') as destination:
                        for chunk in file_obj.chunks():
                            destination.write(chunk)

                    data_to_store[key] = request.build_absolute_uri(settings.MEDIA_URL + file_path)
                else:
                    data_to_store[key] = value

            try:
                ContentData.objects.create(
                    menu=menu,
                    component=component,
                    data=data_to_store
                )
                messages.success(request, f"Content added successfully for {component.component_name}!")
                return redirect('content_data_list', menu_id=menu.id)
            except Exception as e:
                messages.error(request, f"Error saving content: {str(e)}")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")

    return redirect('content_data_list', menu_id=menu.id)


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
    content_qs = ContentData.active_objects.filter(menu=menu_id)

    # Get all available components for the dropdown
    components = ComponentMapping.objects.all().order_by('component_name')

    context = {
        "menu": menu_obj,
        "contents": content_qs,
        "components": components
    }
    return render(request, "pageSection/page_content_list.html", context)


@login_required
def get_component_form(request, component_id):
    """AJAX endpoint to get dynamic form fields for a component"""
    try:
        component = get_object_or_404(ComponentMapping, id=component_id)

        # Use your existing dynamic form generator
        DynamicFormClass = generate_dynamic_form(component)
        form = DynamicFormClass()

        # Render form fields as HTML
        form_html = ""
        for field_name, field in form.fields.items():
            form_html += f'<div class="mb-3">'
            form_html += f'<label for="{field_name}" class="form-label">{field.label}</label>'

            # Render the field with proper CSS classes
            field.widget.attrs.update({'class': 'form-control'})
            if isinstance(field.widget, forms.Textarea):
                field.widget.attrs.update({'rows': 4})
            elif isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update({'class': 'form-check-input'})
                form_html += f'<div class="form-check">'
                form_html += field.widget.render(field_name, None)
                form_html += f'<label class="form-check-label" for="{field_name}">{field.label}</label>'
                form_html += f'</div>'
                form_html += '</div>'
                continue

            form_html += field.widget.render(field_name, None)

            if field.help_text:
                form_html += f'<div class="form-text">{field.help_text}</div>'
            form_html += '</div>'

        return JsonResponse({
            'success': True,
            'html': form_html,
            'component_name': component.component_name,
            'fields_count': len(form.fields)
        })

    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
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
    return render(request, 'contents/delete_content.html', {"content": content})

