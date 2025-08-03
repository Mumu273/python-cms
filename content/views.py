from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.urls import reverse

from menu.models import Menu
from .models import ContentData
from django.contrib.auth.decorators import login_required
from component.models import ComponentMapping
from content.forms import generate_dynamic_form
from django.contrib import messages
from django import forms
from external.generator.field_generator import generate_dynamic_form
from external.get_content_dict import get_content_value
from language.models import Language
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from external.generator.group_cleaned_data_generator import get_cleaned_data
from django.forms.widgets import FileInput
from core import settings
from urllib.parse import unquote, urlparse
import os
from mimetypes import guess_type
from io import BytesIO
from django.core.files.uploadedfile import InMemoryUploadedFile


@login_required
def add_content_data(request, menu_id):
    DynamicFormClassSingle = DynamicFormClassGroup = component = None
    form_single = form_group = None
    menu = get_object_or_404(Menu, id=menu_id)
    components = ComponentMapping.objects.filter(is_active=True)
    languages = Language.objects.all()
    if request.method == 'POST':
        post_single = {}
        post_group = {}
        files_single = {}
        files_group = {}
        data_single_lang = {}
        data_group_lang = {}
        valid_group = True

        none_removed_files_group_dict = {}
        # lang = Language.objects.filter(id=request.POST.get('lang', None)).first()

        component_id = request.GET.get("component_id") or request.POST.get("component_id")
        component = components.filter(id=component_id).first()

        # Generate form classes
        if component.component_property_single:
            DynamicFormClassSingle = generate_dynamic_form(component_property=component.component_property_single)

        if component.component_property_group:
            DynamicFormClassGroup = generate_dynamic_form(component_property=component.component_property_group)

        for key in request.POST:
            if key.startswith("group__"):
                values = request.POST.getlist(key)
                post_group[key.replace("group__", "")] = values
            else:
                post_single[key] = request.POST[key]

        for key in request.FILES:
            if key.startswith("group__"):
                files = request.FILES.getlist(key)
                none_removed_files = [file for file in files if not file.name.startswith("none")]
                files_group[key.replace("group__", "")] = files
                none_removed_files_group_dict[key.replace("group__", "")] = none_removed_files
            else:
                files_single[key] = request.FILES[key]

        if DynamicFormClassSingle:
            form_single = DynamicFormClassSingle(request.POST, files_single)
        if DynamicFormClassGroup:
            form_group = get_cleaned_data(post_group, files_group, none_removed_files_group_dict, DynamicFormClassGroup, request)
        valid_single = form_single.is_valid() if form_single else True

        if valid_single and valid_group:
            content_data_single = {}
            content_data_group_list = []

            if form_single:
                post_data = request.POST.copy()
                for key, value in form_single.cleaned_data.items():
                    content_data_single[key] = get_content_value(
                        request, value, key, post_data
                    )

            if form_group:
                for item in form_group.cleaned_data:
                    content_data_group = {}
                    for key, value in item.items():
                        content_data_group[key] = get_content_value(
                            request, value, key, request.POST
                        )
                    content_data_group_list.append(content_data_group)
            try:
                # data_single_lang[f"{lang.code}"] = content_data_single
                # data_group_lang[f"{lang.code}"] = content_data_group_list
                # content_data_single = data_single_lang or None
                # content_data_group_list = data_group_lang or None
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
    return render(request, 'content/add_content.html', {
        'form_single': form_single,
        'form_group': form_group,
        'components': components,
        'component': component,
        'menu': menu,
        'languages': languages
    })

@login_required
def update_content_data(request, content_id):
    content = get_object_or_404(ContentData, id=content_id)
    components = ComponentMapping.objects.filter(is_active=True)
    menu = content.menu
    # languages = Language.objects.all()

    # lang = languages.filter(id=request.GET.get('lang_id') or request.POST.get('lang')).first()
    component = components.filter(id=content.component.id).first()

    DynamicFormClassSingle = DynamicFormClassGroup = None
    form_single = form_group = None

    if component.component_property_single:
        DynamicFormClassSingle = generate_dynamic_form(component.component_property_single)

    if component.component_property_group:
        DynamicFormClassGroup = generate_dynamic_form(component.component_property_group)

    if request.method == 'POST':
        post_single = {}
        post_group = {}
        files_single = {}
        files_group = {}
        existing_single = {}
        existing_group = {}
        none_removed_files_group_dict = {}

        for key in request.POST:
            if key.startswith("group__"):
                post_group[key.replace("group__", "")] = request.POST.getlist(key)
            elif key.startswith("existing__group__"):
                existing_group[key.replace("existing__group__", '')] = request.POST.getlist(key)
            elif key.startswith("existing_"):
                existing_single[key.replace("existing_", "")] = request.POST.get(key)
            else:
                post_single[key] = request.POST[key]

        for key in post_group:
            if key in existing_group:
                updated_values = []
                for l1, l2 in zip(post_group[key], existing_group[key]):
                    updated_values.append(l2 if (not l1 or "none" in l1) and l2 else l1)
                post_group[key] = updated_values

        for key in request.FILES:
            if key.startswith("group__"):
                files = request.FILES.getlist(key)
                new_files = []
                for index, file in enumerate(files):
                    if file.name.startswith("none"):
                        group_field_name = key.replace("group__", "")
                        existing_list = existing_group.get(group_field_name, [])
                        new_files.append(existing_list[index] if index < len(existing_list) else file)
                    else:
                        new_files.append(file)
                files_group[key.replace("group__", "")] = new_files
                none_removed_files_group_dict[key.replace("group__", "")] = [f for f in new_files if not isinstance(f, str)]
            elif "none" in request.FILES[key].name and f"existing_{key}" in request.POST:
                # handle single file restore from existing path


                existing_url = request.POST.get(f"existing_{key}", "").replace("\\", "/")
                decoded_url = unquote(existing_url)
                parsed_path = urlparse(decoded_url).path
                clean_path = parsed_path.replace("\\", "/")

                media_url = settings.MEDIA_URL
                relative_path = clean_path[len(media_url):] if clean_path.startswith(media_url) else clean_path
                relative_path = os.path.normpath(relative_path)
                full_path = os.path.join(settings.MEDIA_ROOT, relative_path)

                if os.path.isfile(full_path):
                    with open(full_path, 'rb') as f:
                        file_content = f.read()
                    file_io = BytesIO(file_content)
                    file_name = os.path.basename(full_path)
                    content_type, _ = guess_type(full_path)
                    content_type = content_type or 'application/octet-stream'
                    file_size = file_io.getbuffer().nbytes

                    in_memory_file = InMemoryUploadedFile(
                        file=file_io,
                        field_name=key,
                        name=file_name,
                        content_type=content_type,
                        size=file_size,
                        charset=None
                    )
                    files_single[key] = in_memory_file

        if DynamicFormClassSingle:
            form_single = DynamicFormClassSingle(post_single, files_single)
        if DynamicFormClassGroup:
            form_group = get_cleaned_data(post_group, files_group, none_removed_files_group_dict, DynamicFormClassGroup, request)

        valid_single = form_single.is_valid() if form_single else True

        if valid_single or form_group:
            content_data_single = {}
            content_data_group_list = []

            if form_single:
                for key, value in form_single.cleaned_data.items():
                    content_data_single[key] = get_content_value(request, value)

            if form_group:
                for item in form_group.cleaned_data:
                    group_data = {}
                    for key, value in item.items():
                        group_data[key] = get_content_value(request, value)
                    content_data_group_list.append(group_data)

            try:
                # data_single = content.data_single or {}
                # data_group = content.data_group or {}
                #
                # data_single[lang.code] = content_data_single
                # data_group[lang.code] = content_data_group_list

                content.data_single = content_data_single
                content.data_group = content_data_group_list
                content.save()

                messages.success(request, f"Content updated successfully for {component.component_name}!")
                return redirect('content_data_list', menu_id=menu.id)
            except Exception as e:
                messages.error(request, f"Error saving content: {str(e)}")
        else:
            for form in [form_single, form_group]:
                if form:
                    for field, errors in form.errors.items():
                        for error in errors:
                            messages.error(request, f"{field}: {error}")

    else:
        # Populate initial form values from language-specific data
        # initial_single = (content.data_single or {}).get(lang.code, {}) if lang else {}
        # initial_group = (content.data_group or {}).get(lang.code, []) if lang else []

        if DynamicFormClassSingle:
            form_single = DynamicFormClassSingle(initial=content.data_single)
        if DynamicFormClassGroup:
            form_group = DynamicFormClassGroup(initial=content.data_group)

    return render(request, 'content/update_content.html', {
        'form_single': form_single,
        'form_group': form_group,
        'components': components,
        'component': component,
        'menu': menu,
        'content': content,
    })

@login_required
def content_data_list(request, menu_id):
    menu_obj = get_object_or_404(Menu, id=menu_id)
    content_qs = ContentData.objects.filter(menu=menu_id)
    show_trash = request.GET.get('show') == 'trash'
    model_name = "Content"
    if not show_trash:
        content_qs = content_qs.filter(is_active=True)
    else:
        content_qs = content_qs.filter(is_active=False)
    paginator = Paginator(content_qs, 10)  # 10 items per page

    page = request.GET.get("page")
    try:
        content_qs = paginator.page(page)
    except PageNotAnInteger:
        content_qs = paginator.page(1)
    except EmptyPage:
        content_qs = paginator.page(paginator.num_pages)

    # if request.GET.get("lang"):
    #     content_qs = content_qs.filter(lang=request.GET.get("lang"))

    # Get all available components for the dropdown
    components = ComponentMapping.objects.all().order_by('component_name')

    context = {
        "menu": menu_obj,
        "contents": content_qs,
        "components": components,
        "show_trash": show_trash,
        "model_name": model_name
    }
    return render(request, "content/page_content_list.html", context)

@login_required
def get_component_form(request, component_id):
    """AJAX endpoint to return form fields for a selected component (single + group sections)"""
    try:
        component = get_object_or_404(ComponentMapping, id=component_id)

        form_html = ""
        form_single = form_group = None

        if component.component_property_single:
            DynamicFormSingle = generate_dynamic_form(component.component_property_single)
            form_single = DynamicFormSingle()

        if component.component_property_group:
            DynamicFormGroup = generate_dynamic_form(component.component_property_group)
            form_group = DynamicFormGroup()

        # ========== SINGLE CONTENT ==========
        if form_single:
            form_html += '<div class="mb-4 p-3 border rounded">'
            form_html += '<h6 class="text-primary">Single Content</h6>'
            form_html += '<div id="singleContentSection">'

            handled = set()

            for field_name, field in form_single.fields.items():
                if field_name in handled:
                    continue

                field.widget.attrs.update({'class': 'form-control'})
                field_type = field.__class__.__name__.lower()

                if 'image' in field_type:
                    # Start image block
                    form_html += f'<div class="image-field-block mb-3 border p-3 rounded">'
                    form_html += f'<label for="{field_name}" class="form-label">{field.label}</label>'
                    form_html += field.widget.render(field_name, None)
                    form_html += '<div class="image-preview-container mt-2"></div>'

                    # Title field
                    title_key = f"{field_name}_title"
                    if title_key in form_single.fields:
                        title_field = form_single.fields[title_key]
                        title_field.widget.attrs.update({'class': 'form-control mt-2'})
                        form_html += f'<label for="{title_key}" class="form-label mt-2">Image Title</label>'
                        form_html += title_field.widget.render(title_key, None)
                        handled.add(title_key)

                    # Alt text field
                    alt_key = f"{field_name}_alt_text"
                    if alt_key in form_single.fields:
                        alt_field = form_single.fields[alt_key]
                        alt_field.widget.attrs.update({'class': 'form-control mt-2'})
                        form_html += f'<label for="{alt_key}" class="form-label mt-2">Alt Text</label>'
                        form_html += alt_field.widget.render(alt_key, None)
                        handled.add(alt_key)

                    form_html += '</div>'  # End image block

                else:
                    form_html += f'<div class="mb-3">'
                    form_html += f'<label for="{field_name}" class="form-label">{field.label}</label>'
                    form_html += field.widget.render(field_name, None)
                    form_html += '</div>'

                handled.add(field_name)

            form_html += '</div>'  # End #singleContentSection

            form_html += """
                <div class="group-btns">
                    <button type="button" class="btn btn-warning btn-sm" id="clearSingleContentBtn">
                        Clear
                    </button>
                </div>
            """
            form_html += '</div>'  # End single content wrapper

        # ========== GROUP CONTENT ==========
        if form_group:
            form_html += '<div class="mb-4 p-3 border rounded">'
            form_html += '<h6 class="text-success">Group Content</h6>'
            form_html += '<div id="groupContentSection">'
            form_html += '<div class="group-wrapper mb-3 border p-3 rounded">'

            handled = set()

            for field_name, field in form_group.fields.items():
                if field_name in handled:
                    continue

                array_field_name = f"group__{field_name}"
                field.widget.attrs.update({'class': 'form-control'})
                field_type = field.__class__.__name__.lower()

                if 'image' in field_type:
                    form_html += f'<div class="image-field-block mb-3 border p-3 rounded">'
                    form_html += f'<label for="{array_field_name}" class="form-label">{field.label}</label>'
                    form_html += field.widget.render(array_field_name, None)
                    form_html += '<div class="image-preview-container mt-2"></div>'

                    title_key = f"{field_name}_title"
                    if title_key in form_group.fields:
                        title_field = form_group.fields[title_key]
                        title_field.widget.attrs.update({'class': 'form-control mt-2'})
                        form_html += f'<label for="group__{title_key}" class="form-label mt-2">Image Title</label>'
                        form_html += title_field.widget.render(f"group__{title_key}", None)
                        handled.add(title_key)

                    alt_key = f"{field_name}_alt_text"
                    if alt_key in form_group.fields:
                        alt_field = form_group.fields[alt_key]
                        alt_field.widget.attrs.update({'class': 'form-control mt-2'})
                        form_html += f'<label for="group__{alt_key}" class="form-label mt-2">Alt Text</label>'
                        form_html += alt_field.widget.render(f"group__{alt_key}", None)
                        handled.add(alt_key)

                    form_html += '</div>'  # End image block

                else:
                    form_html += f'<div class="mb-3">'
                    form_html += f'<label for="{array_field_name}" class="form-label">{field.label}</label>'
                    form_html += field.widget.render(array_field_name, None)
                    form_html += '</div>'

                handled.add(field_name)

            form_html += '</div>'  # .group-wrapper
            form_html += '</div>'  # #groupContentSection

            form_html += """
                <button type="button" class="btn btn-sm" id="addGroupContentBtn" style="background-color: #003366; color: white">
                    <i class="fas fa-plus-circle me-1"></i>Add Group Content
                </button>
            """
            form_html += '</div>'  # End group content wrapper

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
def get_component_form_update(request, component_id, content_id):
    try:
        component = get_object_or_404(ComponentMapping, id=component_id)
        content = get_object_or_404(ContentData, id=content_id, component=component)

        form_html = ""
        form_single = form_group = None

        # ========== SINGLE CONTENT SECTION ==========
        if component.component_property_single:
            DynamicFormSingle = generate_dynamic_form(component.component_property_single)
            initial_data = content.data_single or {}
            form_single = DynamicFormSingle(initial=initial_data)

            form_html += '<div class="mb-4 p-3 border rounded">'
            form_html += '<h6 class="text-primary">Single Content</h6>'
            form_html += '<div id="singleContentSection">'

            handled = set()

            for field_name, field in form_single.fields.items():
                if field_name in handled:
                    continue

                field.widget.attrs.update({'class': 'form-control'})
                field_type = field.__class__.__name__.lower()
                value = initial_data.get(field_name)

                if isinstance(field.widget, FileInput) or 'image' in field_type:
                    # Start image block
                    form_html += f'<div class="image-field-block mb-3 border p-3 rounded">'
                    form_html += f'<label for="{field_name}" class="form-label">{field.label}</label>'
                    form_html += field.widget.render(field_name, value)

                    # Preview + hidden field
                    file_url = value if isinstance(value, str) else getattr(value, 'url', None)
                    preview_html = ""
                    if file_url:
                        if file_url.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif')):
                            preview_html += f'<div class="image-preview-container mt-2"><img src="{file_url}" alt="Image" style="max-width: 150px;"></div>'
                        else:
                            preview_html += f'<div class="image-preview-container mt-2"><a href="{file_url}" target="_blank">Current File</a></div>'
                        preview_html += f'<input type="hidden" name="existing_{field_name}" value="{file_url}">'
                    else:
                        preview_html += f'<input type="hidden" name="existing_{field_name}" value="">'
                    form_html += preview_html

                    # Title field
                    title_key = f"{field_name}_title"
                    if title_key in form_single.fields:
                        title_val = initial_data.get(title_key, "")
                        title_field = form_single.fields[title_key]
                        title_field.widget.attrs.update({'class': 'form-control mt-2'})
                        form_html += f'<label for="{title_key}" class="form-label mt-2">Image Title</label>'
                        form_html += title_field.widget.render(title_key, title_val)
                        handled.add(title_key)

                    # Alt text field
                    alt_key = f"{field_name}_alt_text"
                    if alt_key in form_single.fields:
                        alt_val = initial_data.get(alt_key, "")
                        alt_field = form_single.fields[alt_key]
                        alt_field.widget.attrs.update({'class': 'form-control mt-2'})
                        form_html += f'<label for="{alt_key}" class="form-label mt-2">Alt Text</label>'
                        form_html += alt_field.widget.render(alt_key, alt_val)
                        handled.add(alt_key)

                    form_html += '</div>'  # End image block
                else:
                    form_html += f'''
                        <div class="mb-3">
                            <label class="form-label" for="{field_name}">{field.label}</label>
                            {field.widget.render(field_name, value)}
                        </div>
                    '''

                handled.add(field_name)

            form_html += '</div>'  # End singleContentSection
            form_html += """
                <div class="group-btns">
                    <button type="button" class="btn btn-warning btn-sm" id="clearSingleContentBtn">
                        Clear
                    </button>
                </div>
            """
            form_html += '</div>'  # End single content wrapper

        # ========== GROUP CONTENT SECTION ==========
        if component.component_property_group:
            DynamicFormGroup = generate_dynamic_form(component.component_property_group)
            data_group = content.data_group or [{}]

            form_html += '<div class="mb-4 p-3 border rounded">'
            form_html += '<h6 class="text-success">Group Content</h6>'
            form_html += '<div id="groupContentSection">'

            for group_instance in data_group:
                form_group = DynamicFormGroup(initial=group_instance)
                form_html += '<div class="group-wrapper mb-3 border p-3 rounded">'
                handled = set()

                for field_name, field in form_group.fields.items():
                    if field_name in handled:
                        continue

                    field.widget.attrs.update({'class': 'form-control'})
                    field_type = field.__class__.__name__.lower()
                    field_input_name = f"group__{field_name}"
                    value = group_instance.get(field_name)

                    if isinstance(field.widget, FileInput) or 'image' in field_type:
                        form_html += f'<div class="image-field-block mb-3 border p-3 rounded">'
                        form_html += f'<label for="{field_input_name}" class="form-label">{field.label}</label>'
                        form_html += field.widget.render(field_input_name, value)

                        file_url = value if isinstance(value, str) else getattr(value, 'url', None)
                        preview_html = ""
                        if file_url:
                            if file_url.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif')):
                                preview_html += f'<div class="image-preview-container mt-2"><img src="{file_url}" alt="Image" style="max-width: 150px;"></div>'
                            else:
                                preview_html += f'<div class="image-preview-container mt-2"><a href="{file_url}" target="_blank">Current File</a></div>'
                            preview_html += f'<input type="hidden" name="existing__group__{field_name}" value="{file_url}">'
                        else:
                            preview_html += f'<input type="hidden" name="existing__group__{field_name}" value="">'
                        form_html += preview_html

                        # Title field
                        title_key = f"{field_name}_title"
                        if title_key in form_group.fields:
                            title_val = group_instance.get(title_key, "")
                            title_field = form_group.fields[title_key]
                            title_field.widget.attrs.update({'class': 'form-control mt-2'})
                            form_html += f'<label for="group__{title_key}" class="form-label mt-2">Image Title</label>'
                            form_html += title_field.widget.render(f"group__{title_key}", title_val)
                            handled.add(title_key)

                        # Alt text field
                        alt_key = f"{field_name}_alt_text"
                        if alt_key in form_group.fields:
                            alt_val = group_instance.get(alt_key, "")
                            alt_field = form_group.fields[alt_key]
                            alt_field.widget.attrs.update({'class': 'form-control mt-2'})
                            form_html += f'<label for="group__{alt_key}" class="form-label mt-2">Alt Text</label>'
                            form_html += alt_field.widget.render(f"group__{alt_key}", alt_val)
                            handled.add(alt_key)

                        form_html += '</div>'  # End image block
                    else:
                        form_html += f'''
                            <div class="mb-3">
                                <label class="form-label" for="{field_input_name}">{field.label}</label>
                                {field.widget.render(field_input_name, value)}
                            </div>
                        '''

                    handled.add(field_name)

                form_html += '</div>'  # end .group-wrapper

            form_html += """
                <button type="button" class="btn btn-sm mt-2" id="addGroupContentBtn" style="background-color: #003366; color: white">
                    <i class="fas fa-plus-circle me-1"></i>Add Group Content
                </button>
            """
            form_html += '</div>'  # end #groupContentSection
            form_html += '</div>'  # end outer group section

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
        return JsonResponse({'success': False, 'error': f"Error loading form: {str(e)}"})


@login_required
def view_component_form(request, component_id, content_id):
    try:
        component = get_object_or_404(ComponentMapping, id=component_id)
        content = get_object_or_404(ContentData, id=content_id, component=component)

        data_single_lang = content.data_single or {}
        raw_group_data = content.data_group or [{}]
        data_group_lang = raw_group_data if raw_group_data else [{}]

        form_html = ""

        # SINGLE CONTENT
        if component.component_property_single:
            DynamicFormSingle = generate_dynamic_form(component.component_property_single)
            form_single = DynamicFormSingle(initial=data_single_lang)

            form_html += '<div class="mb-4 p-3 border rounded">'
            form_html += '<h6 class="text-primary">Single Content</h6>'
            form_html += '<div id="singleContentSection">'

            handled = set()

            for field_name, field in form_single.fields.items():
                if field_name in handled:
                    continue

                field.widget.attrs.update({'class': 'form-control'})
                value = data_single_lang.get(field_name, None)
                value = "" if str(value).lower() in ["none", "null", "undefined"] else value

                field_type = field.__class__.__name__.lower()

                # readonly or display:none based on field type
                readonly_attrs = {'readonly': 'readonly'}
                if isinstance(field, (forms.FileField, forms.ImageField)):
                    readonly_attrs = {'style': 'display:none;'}
                elif isinstance(field.widget, (forms.Textarea, forms.Select)):
                    readonly_attrs = {'disabled': 'disabled'}

                # Render the field widget with pre-filled value & readonly attrs
                rendered_field = field.widget.render(field_name, value, attrs=readonly_attrs)

                if 'image' in field_type:
                    # Image block container
                    form_html += f'<div class="image-field-block mb-3 border p-3 rounded">'
                    form_html += f'<label for="{field_name}" class="form-label">{field.label}</label>'
                    form_html += rendered_field

                    # Image preview (if file/url available)
                    if value:
                        file_url = value if isinstance(value, str) else getattr(value, 'url', None)
                        if file_url:
                            if file_url.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif')):
                                form_html += f'<div class="image-preview-container mt-2"><img src="{file_url}" alt="Image preview" style="max-width: 150px;"></div>'
                            else:
                                form_html += f'<div class="image-preview-container mt-2"><a href="{file_url}" target="_blank">Current file</a></div>'
                    else:
                        form_html += '<div class="image-preview-container mt-2"></div>'

                    # Image title field
                    title_key = f"{field_name}_title"
                    if title_key in form_single.fields:
                        title_value = data_single_lang.get(title_key, '')
                        title_field = form_single.fields[title_key]
                        title_field.widget.attrs.update({'class': 'form-control mt-2', 'readonly': 'readonly'})
                        rendered_title = title_field.widget.render(title_key, title_value)
                        form_html += f'<label for="{title_key}" class="form-label mt-2">Image Title</label>'
                        form_html += rendered_title
                        handled.add(title_key)

                    # Image alt text field
                    alt_key = f"{field_name}_alt_text"
                    if alt_key in form_single.fields:
                        alt_value = data_single_lang.get(alt_key, '')
                        alt_field = form_single.fields[alt_key]
                        alt_field.widget.attrs.update({'class': 'form-control mt-2', 'readonly': 'readonly'})
                        rendered_alt = alt_field.widget.render(alt_key, alt_value)
                        form_html += f'<label for="{alt_key}" class="form-label mt-2">Alt Text</label>'
                        form_html += rendered_alt
                        handled.add(alt_key)

                    form_html += '</div>'  # close image-field-block

                else:
                    form_html += f'<div class="mb-3">'
                    form_html += f'<label for="{field_name}" class="form-label">{field.label}</label>'
                    form_html += rendered_field
                    form_html += '</div>'

                handled.add(field_name)

            form_html += '</div>'  # end #singleContentSection

            form_html += """
                <div class="group-btns">
                    <button type="button" class="btn btn-warning btn-sm" id="clearSingleContentBtn">
                        Clear
                    </button>
                </div>
            """
            form_html += '</div>'  # end single content wrapper

        # GROUP CONTENT
        if component.component_property_group:
            DynamicFormGroup = generate_dynamic_form(component.component_property_group)

            form_html += '<div class="mb-4 p-3 border rounded">'
            form_html += '<h6 class="text-success">Group Content</h6>'
            form_html += '<div id="groupContentSection">'

            # For each group instance, render a wrapper with fields prefilled
            for group_instance in data_group_lang:
                form_group = DynamicFormGroup(initial=group_instance)

                form_html += '<div class="group-wrapper mb-3 border p-3 rounded">'
                handled = set()

                for field_name, field in form_group.fields.items():
                    if field_name in handled:
                        continue

                    array_field_name = f"group__{field_name}"
                    field.widget.attrs.update({'class': 'form-control'})
                    value = group_instance.get(field_name, None)
                    value = "" if str(value).lower() in ["none", "null", "undefined"] else value

                    field_type = field.__class__.__name__.lower()

                    readonly_attrs = {'readonly': 'readonly'}
                    if isinstance(field, (forms.FileField, forms.ImageField)):
                        readonly_attrs = {'style': 'display:none;'}
                    elif isinstance(field.widget, (forms.Textarea, forms.Select)):
                        readonly_attrs = {'disabled': 'disabled'}

                    rendered_field = field.widget.render(array_field_name, value, attrs=readonly_attrs)

                    if 'image' in field_type:
                        form_html += f'<div class="image-field-block mb-3 border p-3 rounded">'
                        form_html += f'<label for="{array_field_name}" class="form-label">{field.label}</label>'
                        form_html += rendered_field

                        if value:
                            file_url = value if isinstance(value, str) else getattr(value, 'url', None)
                            if file_url:
                                if file_url.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif')):
                                    form_html += f'<div class="image-preview-container mt-2"><img src="{file_url}" alt="Image preview" style="max-width: 150px;"></div>'
                                else:
                                    form_html += f'<div class="image-preview-container mt-2"><a href="{file_url}" target="_blank">Current file</a></div>'
                        else:
                            form_html += '<div class="image-preview-container mt-2"></div>'

                        title_key = f"{field_name}_title"
                        if title_key in form_group.fields:
                            title_value = group_instance.get(title_key, '')
                            title_field = form_group.fields[title_key]
                            title_field.widget.attrs.update({'class': 'form-control mt-2', 'readonly': 'readonly'})
                            rendered_title = title_field.widget.render(f"group__{title_key}", title_value)
                            form_html += f'<label for="group__{title_key}" class="form-label mt-2">Image Title</label>'
                            form_html += rendered_title
                            handled.add(title_key)

                        alt_key = f"{field_name}_alt_text"
                        if alt_key in form_group.fields:
                            alt_value = group_instance.get(alt_key, '')
                            alt_field = form_group.fields[alt_key]
                            alt_field.widget.attrs.update({'class': 'form-control mt-2', 'readonly': 'readonly'})
                            rendered_alt = alt_field.widget.render(f"group__{alt_key}", alt_value)
                            form_html += f'<label for="group__{alt_key}" class="form-label mt-2">Alt Text</label>'
                            form_html += rendered_alt
                            handled.add(alt_key)

                        form_html += '</div>'  # close image-field-block

                    else:
                        form_html += f'<div class="mb-3">'
                        form_html += f'<label for="{array_field_name}" class="form-label">{field.label}</label>'
                        form_html += rendered_field
                        form_html += '</div>'

                    handled.add(field_name)

                form_html += '</div>'  # close .group-wrapper

            form_html += '</div>'  # close #groupContentSection

            form_html += """
                <button type="button" class="btn btn-sm" id="addGroupContentBtn" style="background-color: #003366; color: white">
                    <i class="fas fa-plus-circle me-1"></i>Add Group Content
                </button>
            """
            form_html += '</div>'  # close group content wrapper

        return JsonResponse({
            'success': True,
            'html': form_html,
            'component_name': component.component_name,
            'fields_count': (
                len(form_single.fields) if component.component_property_single else 0
            ) + (
                len(form_group.fields) if component.component_property_group else 0
            )
        })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

@login_required
def view_content(request, content_id):
    content = get_object_or_404(ContentData, id=content_id)
    components = ComponentMapping.objects.filter(is_active=True)
    menu = content.menu


    data_single_lang = content.data_single if content.data_single else {}
    data_group_lang = content.data_group if content.data_group else []

    form_single = form_group = None

    component = components.filter(id=content.component.id).first()
    if component.component_property_single:
        DynamicFormSingle = generate_dynamic_form(component.component_property_single)
        form_single = DynamicFormSingle(initial=data_single_lang)
    if component.component_property_group:
        DynamicFormGroup = generate_dynamic_form(component.component_property_group)
        form_group = DynamicFormGroup(initial=data_group_lang)

    context = {
        'menu': menu,
        'components': components,
        'component': content.component,
        'content': content,
        'form_single': form_single,
        'form_group': form_group,
    }
    return render(request, 'content/view_content.html',
              context)

@login_required
def delete_content(request, content_id):
    content = ContentData.objects.filter(id=content_id).first()
    show_trash = request.GET.get('show') == 'trash'
    url = reverse('content_data_list', kwargs={"menu_id":content.menu.id})
    if not content:
        messages.error(request, "Content not found. Try with a valid project id.")

    if request.method == "POST":
        if show_trash:
            content.delete()
            messages.success(request, "Content successfully deleted permanently!")
        else:
            content.is_active = False
            content.save()
            messages.success(request, "Content successfully deleted temporarily!")
    return redirect(f"{url}?show=trash")

