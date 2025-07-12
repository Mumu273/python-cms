from mimetypes import guess_type

from django.core.files import File
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.utils.datastructures import MultiValueDict
from menu.models import Menu
from .models import ContentData
from django.contrib.auth.decorators import login_required
from component.models import ComponentMapping
from content.forms import generate_dynamic_form, ContentDataForm
from django.contrib import messages
from django import forms
from external.generator.field_generator import generate_dynamic_form
from external.get_content_dict import get_content_value
from language.models import Language
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from external.generator.group_cleaned_data_generator import get_cleaned_data
from django.forms.widgets import FileInput
from urllib.parse import urlparse, unquote
import os
from core import settings
from django.core.files.uploadedfile import InMemoryUploadedFile
from io import BytesIO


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
        lang = Language.objects.filter(id=request.POST.get('lang', None)).first()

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
                for key, value in form_single.cleaned_data.items():
                    content_data_single[key] = get_content_value(request, value)

            if form_group:
                for item in form_group.cleaned_data:
                    content_data_group = {}
                    for key, value in item.items():
                        content_data_group[key] = get_content_value(request, value)
                    content_data_group_list.append(content_data_group)
            try:
                data_single_lang[f"{lang.code}"] = content_data_single
                data_group_lang[f"{lang.code}"] = content_data_group_list
                content_data_single = data_single_lang or None
                content_data_group_list = data_group_lang or None
                content, created = ContentData.objects.update_or_create(
                    menu=menu,
                    component=component,
                    lang=lang,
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
    lang = content.lang
    languages = Language.objects.all()

    component = components.filter(id=content.component.id).first()

    DynamicFormClassSingle = DynamicFormClassGroup = None
    form_single = form_group = None

    if component.component_property_single:
        DynamicFormClassSingle = generate_dynamic_form(component_property=component.component_property_single)

    if component.component_property_group:
        DynamicFormClassGroup = generate_dynamic_form(component_property=component.component_property_group)

    if request.method == 'POST':
        post_single = {}
        post_group = {}
        files_single = {}
        files_group = {}
        valid_group = True
        existing_group = {}
        existing_single = {}

        none_removed_files_group_dict = {}
        lang = Language.objects.filter(id=request.POST.get('lang', None)).first()

        component_id = request.GET.get("component_id") or request.POST.get("component_id")
        component = components.filter(id=component_id).first()

        if component.component_property_single:
            DynamicFormClassSingle = generate_dynamic_form(component_property=component.component_property_single)

        if component.component_property_group:
            DynamicFormClassGroup = generate_dynamic_form(component_property=component.component_property_group)

        for key in request.POST:
            if key.startswith("group__"):
                post_group[key.replace("group__", "")] = request.POST.getlist(key)
            elif key.startswith("existing__group__"):
                existing_group[key.replace("existing__group__", '')] = request.POST.getlist(key)
            elif key.startswith("existing_"):
                existing_single[key.replace("existing_", "")] = request.POST.get(key)
            else:
                post_single[key] = request.POST[key]

        # for key in post_single.keys():
        #     if key in existing_single.keys() and existing_single[key] and not post_single[key]:
        #         post_single[key] = existing_single[key]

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
                        if index < len(existing_list):
                            file_url = existing_list[index]
                            new_files.append(file_url)
                        else:
                            new_files.append(file)
                    else:
                        new_files.append(file)
                files_group[key.replace("group__", "")] = new_files
                none_removed_files_group_dict[key.replace("group__", "")] = [f for f in new_files if not isinstance(f, str)]
            elif key in request.FILES and "none" in request.FILES[key].name and f"existing_{key}" in request.POST:
                existing_url = request.POST.get(f"existing_{key}", "").replace("\\", "/")
                decoded_url = unquote(existing_url)
                parsed_path = urlparse(decoded_url).path
                clean_path = parsed_path.replace("\\", "/")

                # Remove MEDIA_URL prefix if exists
                media_url = settings.MEDIA_URL
                relative_path = clean_path
                if relative_path.startswith(media_url):
                    relative_path = relative_path[len(media_url):]

                # Normalize and build full path
                relative_path = os.path.normpath(relative_path)
                full_path = os.path.join(settings.MEDIA_ROOT, relative_path)

                if os.path.isfile(full_path):
                    try:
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

                    except FileNotFoundError:
                        print(f"[WARNING] File not found at path: {full_path}")

        if DynamicFormClassSingle:
            form_single = DynamicFormClassSingle(post_single, files_single)
        if DynamicFormClassGroup:
            form_group = get_cleaned_data(post_group, files_group, none_removed_files_group_dict, DynamicFormClassGroup, request)

        valid_single = form_single.is_valid()

        if not valid_single:
            print("[DEBUG] Form Single Errors:")
            for field, errors in form_single.errors.items():
                print(f" - {field}: {errors}")

        if valid_single or form_group:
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
                # content, created = ContentData.objects.update_or_create(
                #     menu=menu,
                #     component=component,
                #     lang=lang,
                #     is_active=True,
                #     defaults={
                #         "data_single": content_data_single or None,
                #         "data_group": content_data_group_list or None,
                #     }
                # )
                if content:
                    content.lang=lang
                    content.data_single = content_data_single or None
                    content.data_group = content_data_group_list or None
                    content.save()
                    messages.success(request, f"Content added successfully for {component.component_name}!")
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
            'languages': languages
        })

    return render(request, 'content/update_content.html', {'menu': menu, 'components': components})

@login_required
def content_data_list(request, menu_id):
    languages = Language.objects.all()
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

    if request.GET.get("lang"):
        content_qs = content_qs.filter(lang=request.GET.get("lang"))

    # Get all available components for the dropdown
    components = ComponentMapping.objects.all().order_by('component_name')

    context = {
        "menu": menu_obj,
        "contents": content_qs,
        "components": components,
        "languages": languages,
        "show_trash": show_trash,
        "model_name": model_name
    }
    return render(request, "content/page_content_list.html", context)

@login_required
def get_component_form(request, component_id):
    """AJAX endpoint to return form fields for a selected component (single + group sections)"""
    try:
        component = get_object_or_404(ComponentMapping, id=component_id)

        form_single = form_group = None
        form_html = ""

        if component.component_property_single:
            DynamicFormSingle = generate_dynamic_form(component_property=component.component_property_single)
            form_single = DynamicFormSingle()

        if component.component_property_group:
            DynamicFormGroup = generate_dynamic_form(component_property=component.component_property_group)
            form_group = DynamicFormGroup()

        # SINGLE CONTENT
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

        # GROUP CONTENT
        if form_group:
            form_html += '<div class="mb-4 p-3 border rounded">'
            form_html += '<h6 class="text-success">Group Content</h6>'
            form_html += '<div id="groupContentSection">'
            form_html += '<div class="group-wrapper mb-3 border p-3 rounded">'
            for field_name, field in form_group.fields.items():
                field.widget.attrs.update({'class': 'form-control'})
                array_field_name = f"group__{field_name}"
                form_html += f'<div class="mb-3">'
                form_html += f'<label for="{field_name}" class="form-label">{field.label}</label>'
                form_html += field.widget.render(array_field_name, None)
                form_html += '</div>'
            # form_html += '<button type="button" class="btn btn-sm btn-danger remove-group-btn mt-2">'
            # form_html += '<i class="fas fa-trash me-1"></i>Remove Group</button>'
            form_html += '</div></div>'
            form_html += """
                <button type="button" class="btn btn-sm" id="addGroupContentBtn" style="background-color: #003366; color: white">
                    <i class="fas fa-plus-circle me-1"></i>Add Group Content
                </button>
            """
            form_html += '</div>'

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
        empty_group_html = ""
        form_single = form_group = None

        # SINGLE CONTENT SECTION
        if component.component_property_single:
            initial_data = content.data_single.copy() if content.data_single else {}
            if 'language' in initial_data:
                initial_data['language'] = content.lang.id if content.lang else None

            DynamicFormSingle = generate_dynamic_form(component.component_property_single)
            form_single = DynamicFormSingle(initial=initial_data)

            form_html += '<div class="mb-4 p-3 border rounded">'
            form_html += '<h6 class="text-primary">Single Content</h6>'

            for field_name, field in form_single.fields.items():
                field.widget.attrs.update({'class': 'form-control'})
                value = content.data_single.get(field_name)

                # Add the class that our JS needs to target for file replacement
                if isinstance(field.widget, FileInput):
                    field.widget.attrs.update({'class': 'form-control single-file-field'})

                rendered = field.widget.render(name=field_name, value=value)

                file_preview_html = ""
                if isinstance(field.widget, FileInput):
                    existing_input_name = f"existing_{field_name}"
                    file_url = value if isinstance(value, str) else getattr(value, 'url', None)

                    if file_url:
                        if file_url.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif')):
                            file_preview_html += f'<br><img src="{file_url}" alt="File" style="max-width: 150px; margin-top: 5px;">'
                        else:
                            file_preview_html += f'<br><a href="{file_url}" target="_blank">Current file</a>'
                        file_preview_html += f'<input type="hidden" name="{existing_input_name}" value="{file_url}">'
                    else:
                        file_preview_html += f'<input type="hidden" name="{existing_input_name}" value="">'

                form_html += f'''
                    <div class="mb-3">
                        <label class="form-label" for="{field_name}">{field.label}</label>
                        {rendered}
                        {file_preview_html}
                    </div>
                '''
            form_html += '</div>'

        # GROUP CONTENT SECTION
        if component.component_property_group:
            DynamicFormGroup = generate_dynamic_form(component.component_property_group)
            form_group = DynamicFormGroup()

            form_html += '<div class="mb-4 p-3 border rounded">'
            form_html += '<h6 class="text-success">Group Content</h6>'
            form_html += '<div id="groupContentSection">'

            data_group = content.data_group or []
            for group_instance in data_group:
                form_html += '<div class="group-wrapper mb-3 border p-3 rounded">'
                for field_name, field in form_group.fields.items():
                    field.widget.attrs.update({'class': 'form-control'})
                    field_input_name = f"group__{field_name}"
                    value = group_instance.get(field_name)
                    rendered = field.widget.render(name=field_input_name, value=value)

                    file_preview_html = ""
                    if isinstance(field.widget, FileInput):
                        existing_input_name = f"existing__group__{field_name}"
                        file_url = value if isinstance(value, str) else getattr(value, 'url', None)
                        if file_url:
                            if file_url.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif')):
                                file_preview_html += f'<br><img src="{file_url}" alt="File" style="max-width: 150px;">'
                            else:
                                file_preview_html += f'<br><a href="{file_url}" target="_blank">Current file</a>'
                            file_preview_html += f'<input type="hidden" name="{existing_input_name}" value="{file_url}">'
                        else:
                            file_preview_html += f'<input type="hidden" name="{existing_input_name}" value="">'

                    form_html += f'''
                        <div class="mb-3">
                            <label class="form-label" for="{field_input_name}">{field.label}</label>
                            {rendered}
                            {file_preview_html}
                        </div>
                    '''
                form_html += '</div>'
            form_html += '</div>'

            form_html += """
                <button type="button" class="btn btn-sm" id="addGroupContentBtn" style="background-color: #003366; color: white">
                    <i class="fas fa-plus-circle me-1"></i>Add Group Content
                </button>
            """
            form_html += '</div>'

            # EMPTY GROUP TEMPLATE
            empty_group_html += '<div class="group-wrapper mb-3 border p-3 rounded">'
            for field_name, field in form_group.fields.items():
                field.widget.attrs.update({'class': 'form-control'})
                field_input_name = f"group__{field_name}"
                rendered = field.widget.render(name=field_input_name, value=None)

                file_preview_html = ""
                if isinstance(field.widget, FileInput):
                    existing_input_name = f"existing__group__{field_name}"
                    file_preview_html = f'<input type="hidden" name="{existing_input_name}" value="">'

                empty_group_html += f'''
                    <div class="mb-3">
                        <label class="form-label" for="{field_input_name}">{field.label}</label>
                        {rendered}
                        {file_preview_html}
                    </div>
                '''
            empty_group_html += '</div>'

        return JsonResponse({
            'success': True,
            'html': form_html,
            'empty_group_html': empty_group_html,
            'component_name': component.component_name,
            'fields_count': (
                                len(form_single.fields) if form_single else 0
                            ) + (
                                len(form_group.fields) if form_group else 0
                            )
        })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


@login_required
def view_component_form(request, component_id, content_id):
    try:
        component = get_object_or_404(ComponentMapping, id=component_id)
        content = get_object_or_404(ContentData, id=content_id, component=component)

        form_single = form_group = None
        form_html = ""

        # Build and fill SINGLE form
        if component.component_property_single:
            DynamicFormSingle = generate_dynamic_form(component.component_property_single)
            form_single = DynamicFormSingle(initial=content.data_single)

        if form_single:
            form_html += '<div class="mb-4 p-3 border rounded">'
            form_html += '<h6 class="text-primary">Single Content</h6>'
            for field_name, field in form_single.fields.items():
                field.widget.attrs.update({'class': 'form-control'})
                value = content.data_single.get(field_name)

                # Clear dummy file values for single content file fields
                if isinstance(field, (forms.FileField, forms.ImageField)):
                    if isinstance(value, str) and value.lower().startswith('none'):
                        value = None

                # Make fields readonly or hidden
                readonly_attrs = {}
                if isinstance(field, (forms.FileField, forms.ImageField)):
                    readonly_attrs = {'style': 'display:none;'}
                elif isinstance(field.widget, (forms.Textarea, forms.Select)):
                    readonly_attrs = {'disabled': 'disabled'}
                else:
                    readonly_attrs = {'readonly': 'readonly'}

                rendered = field.widget.render(name=field_name, value=value, attrs=readonly_attrs)

                file_preview_html = ""
                if isinstance(field, (forms.FileField, forms.ImageField)) and value:
                    file_url = value if isinstance(value, str) else getattr(value, 'url', None)
                    if file_url:
                        if file_url.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif')):
                            file_preview_html = f'<br><img src="{file_url}" alt="File" style="max-width: 150px; margin-top: 5px;">'
                        else:
                            file_preview_html = f'<br><a href="{file_url}" target="_blank">Current file</a>'

                form_html += f'''
                        <div class="mb-3">
                            <label class="form-label" for="{field_name}">{field.label}</label>
                            {rendered}
                            {file_preview_html}
                        </div>
                    '''
            form_html += '</div>'

        # Build and fill GROUP form
        if component.component_property_group:
            DynamicFormGroup = generate_dynamic_form(component.component_property_group)
            form_group = DynamicFormGroup()

        if form_group:
            form_html += '<div class="mb-4 p-3 border rounded">'
            form_html += '<h6 class="text-success">Group Content</h6>'
            form_html += '<div id="groupContentSection">'

            data_group = content.data_group or []

            for group_instance in data_group:
                form_html += '<div class="group-wrapper mb-3 border p-3 rounded">'
                for field_name, field in form_group.fields.items():
                    field.widget.attrs.update({'class': 'form-control'})
                    array_field_name = f"group__{field_name}"
                    value = group_instance.get(field_name)

                    if isinstance(value, str) and value.lower() == 'none':
                        value = None

                    if isinstance(field, (forms.FileField, forms.ImageField)):
                        if isinstance(value, str) and value.lower().startswith('none'):
                            value = None

                    readonly_attrs = {}
                    if isinstance(field, (forms.FileField, forms.ImageField)):
                        readonly_attrs = {'style': 'display:none;'}
                    elif isinstance(field.widget, (forms.Textarea, forms.Select)):
                        readonly_attrs = {'disabled': 'disabled'}
                    else:
                        readonly_attrs = {'readonly': 'readonly'}

                    rendered = field.widget.render(name=array_field_name, value=value, attrs=readonly_attrs)

                    file_preview_html = ""
                    if isinstance(field, (forms.FileField, forms.ImageField)) and value:
                        file_url = value if isinstance(value, str) else getattr(value, 'url', None)
                        if file_url:
                            if file_url.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif')):
                                file_preview_html = f'<br><img src="{file_url}" alt="File" style="max-width: 150px; margin-top: 5px;">'
                            else:
                                file_preview_html = f'<br><a href="{file_url}" target="_blank">Current file</a>'

                    form_html += f'''
                            <div class="mb-3">
                                <label class="form-label" for="{array_field_name}">{field.label}</label>
                                {rendered}
                                {file_preview_html}
                            </div>
                        '''
                form_html += '</div>'

            form_html += '</div>'
            form_html += '</div>'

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
            'error': str(e)
        })

@login_required
def view_content(request, content_id):
    content = get_object_or_404(ContentData, id=content_id)
    components = ComponentMapping.objects.filter(is_active=True)
    menu = content.menu

    DynamicFormClassSingle = DynamicFormClassGroup = None
    form_single = form_group = None

    component = components.filter(id=content.component.id).first()
    if component.component_property_single:
        DynamicFormClassSingle = generate_dynamic_form(component_property=component.component_property_single)

    if component.component_property_group:
        DynamicFormClassGroup = generate_dynamic_form(component_property=component.component_property_group)
    if DynamicFormClassSingle:
        form_single = DynamicFormClassSingle()
    if DynamicFormClassGroup:
        form_group = DynamicFormClassGroup()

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
    if not content:
        messages.error(request, "Content not found. Try with a valid project id.")

    if request.method == "POST":
        content.is_active = False
        content.save()
        messages.success(request, "Content successfully deleted!")
        return redirect("content_data_list", menu_id=content.menu.id)
    return render(request, 'partials/modals/content/delete_content.html', {"content": content})

