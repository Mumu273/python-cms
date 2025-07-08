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
        group_list = []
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

    # Generate form classes
    if component.component_property_single:
        DynamicFormClassSingle = generate_dynamic_form(component_property=component.component_property_single)

    if component.component_property_group:
        DynamicFormClassGroup = generate_dynamic_form(component_property=component.component_property_group)

    if request.method == 'POST':
        post_single = {}
        post_group = {}
        files_single = {}
        files_group = {}
        values = []
        valid_group = True
        existing_group = {}
        existing_single = {}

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
            elif key.startswith("existing__group__"):
                ex_values = request.POST.getlist(key)
                existing_group[key.replace("existing__group__", '')] = ex_values
            # elif key.startswith("existing_") and "group__" not in key:
            #     existing_single[key.replace("existing_", "")] = request.POST.getlist(key)
            else:
                post_single[key] = request.POST[key]

        for key, value in post_group.items():
            for ex_key, ex_value in existing_group.items():
                if key == ex_key:
                    values.clear()
                    values = [
                        l2 if "none" in l1 and "none" not in l2 else l1
                        for l1, l2 in zip(value, ex_value)
                    ]
                    post_group[key] = values

        # for key, value in post_single:
        #     for ex_key, ex_value in existing_single:
        #         if key == ex_key:
        #             values.clear()
        #             values = [
        #                 l2 if "none" in l1 and "none" not in l2 else l1
        #                 for l1, l2 in zip(value, ex_value)
        #             ]

        for key in request.FILES:
            # if key.startswith("group__"):
            #     for item in request.Files[key]:
            #         if item.name.startswith("none"):
            #             if key.split("_")[-1] ==
            # if key.startswith("existing__group__"):
            #     pass

            if key.startswith("group__"):
                files = request.FILES.getlist(key)
                none_removed_files = [file for file in files if not file.name.startswith("none")]
                files_group[key.replace("group__", "")] = files
                none_removed_files_group_dict[key.replace("group__", "")] = none_removed_files
            else:
                files_single[key] = request.FILES[key] if not f"existing_{key}" in request.POST.keys() and not request.POST[f"existing_{key}"] else request.POST[f"existing_{key}"]

        if DynamicFormClassSingle:
            form_single = DynamicFormClassSingle(request.POST, files_single)
        if DynamicFormClassGroup:
            form_group = get_cleaned_data(post_group, files_group, none_removed_files_group_dict, DynamicFormClassGroup,
                                          request)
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
                    lang=lang,
                    is_active=True,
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

    # Fallback render
    return render(request, 'content/update_content.html',
                  {'menu': menu, 'components': components})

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
    """
    AJAX endpoint to return pre-filled form fields for updating content
    AND an empty group form template for adding new groups cleanly.
    """
    try:
        component = get_object_or_404(ComponentMapping, id=component_id)
        content = get_object_or_404(ContentData, id=content_id, component=component)

        form_single = form_group = None
        form_html = ""
        empty_group_html = ""

        # SINGLE CONTENT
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

                rendered = field.widget.render(name=field_name, value=value)

                file_preview_html = ""
                if isinstance(field, (forms.FileField, forms.ImageField)) and value:
                    file_url = value if isinstance(value, str) else getattr(value, 'url', None)
                    if file_url:
                        if file_url.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif')):
                            file_preview_html = f'<br><img src="{file_url}" alt="File" style="max-width: 150px; margin-top: 5px;">'
                        else:
                            file_preview_html = f'<br><a href="{file_url}" target="_blank">Current file</a>'
                        file_preview_html += f'<input type="hidden" name="existing_{field_name}" value="{file_url}">'

                form_html += f'''
                    <div class="mb-3">
                        <label class="form-label" for="{field_name}">{field.label}</label>
                        {rendered}
                        {file_preview_html}
                    </div>
                '''
            form_html += '</div>'

        # GROUP CONTENT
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
                    array_field_name = f"group__{field_name}"
                    value = group_instance.get(field_name)

                    rendered = field.widget.render(name=array_field_name, value=value)

                    file_preview_html = ""
                    if isinstance(field, (forms.FileField, forms.ImageField)) and value:
                        file_url = value if isinstance(value, str) else getattr(value, 'url', None)
                        if file_url:
                            if file_url.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif')):
                                file_preview_html = f'<br><img src="{file_url}" alt="File" style="max-width: 150px; margin-top: 5px;">'
                            else:
                                file_preview_html = f'<br><a href="{file_url}" target="_blank">Current file</a>'
                            file_preview_html += f'<input type="hidden" name="existing__group__{field_name}" value="{file_url}">'

                    form_html += f'''
                        <div class="mb-3">
                            <label class="form-label" for="{array_field_name}">{field.label}</label>
                            {rendered}
                            {file_preview_html}
                        </div>
                    '''
                form_html += '</div>'  # end .group-wrapper

            form_html += '</div>'  # end #groupContentSection

            form_html += """
                <button type="button" class="btn btn-sm" id="addGroupContentBtn" style="background-color: #003366; color: white">
                    <i class="fas fa-plus-circle me-1"></i>Add Group Content
                </button>
            """
            form_html += '</div>'  # end outer group section

            # Empty group template for JS cloning
            empty_group_html += '<div class="group-wrapper mb-3 border p-3 rounded">'
            for field_name, field in form_group.fields.items():
                field.widget.attrs.update({'class': 'form-control'})
                array_field_name = f"group__{field_name}"
                rendered = field.widget.render(name=array_field_name, value=None)

                empty_group_html += f'''
                    <div class="mb-3">
                        <label class="form-label" for="{array_field_name}">{field.label}</label>
                        {rendered}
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
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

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

