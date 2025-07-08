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
        files_group_multi = MultiValueDict()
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
            data = {}
            if len(post_group) != 0 and len(files_group) != 0:
                first_key = next(iter(post_group))
                first_value = post_group[first_key]

                for i in range(0,len(first_value)):
                    data = {
                        **{k: v[i] for k, v in post_group.items()},
                        **{k: v[i] for k, v in files_group.items()}
                    }
                    for key, files in none_removed_files_group_dict.items():
                        for file in files:
                            files_group_multi.appendlist(key, file)
                    form_group = DynamicFormClassGroup(request.POST, files_group_multi)
                    valid_group = form_group.is_valid()
                    if valid_group:
                        group_list.append(data)
                        form_group.cleaned_data = group_list
            elif len(post_group) == 0 and len(files_group) != 0:
                first_key = next(iter(files_group))
                first_value = files_group[first_key]

                for i in range(0, len(first_value)):
                    data = {
                        **{k: v[i] for k, v in files_group.items()}
                    }
                    for key, files in none_removed_files_group_dict.items():
                        for file in files:
                            files_group_multi.appendlist(key, file)
                    form_group = DynamicFormClassGroup(request.POST, files_group_multi)
                    valid_group = form_group.is_valid()
                    if valid_group:
                        group_list.append(data)
                        form_group.cleaned_data = group_list
            elif len(post_group) != 0 and len(files_group) == 0:
                first_key = next(iter(post_group))
                first_value = post_group[first_key]

                for i in range(0, len(first_value)):
                    data = {
                        **{k: v[i] for k, v in post_group.items()},
                    }
                    for key, files in none_removed_files_group_dict.items():
                        for file in files:
                            files_group_multi.appendlist(key, file)
                    form_group = DynamicFormClassGroup(request.POST, files_group_multi)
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
    language = content.lang
    languages = Language.objects.all()

    component = components.filter(id=content.component.id).first()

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
        none_removed_files_group_dict = {}
        valid_group = True

        # Separate POST data for single and group fields
        for key in request.POST:
            if key.startswith("group__"):
                values = request.POST.getlist(key)
                post_group[key.replace("group__", "")] = values
            else:
                post_single[key] = request.POST[key]

        # Separate FILES for single and group fields
        for key in request.FILES:
            if key.startswith("group__"):
                files = request.FILES.getlist(key)
                none_removed_files = [file for file in files if not file.name.startswith("none")]
                files_group[key.replace("group__", "")] = files
                none_removed_files_group_dict[key.replace("group__", "")] = none_removed_files
            else:
                files_single[key] = request.FILES[key]

        # Instantiate single form with data and files
        if DynamicFormClassSingle:
            form_single = DynamicFormClassSingle(post_single, files_single)

        # Process group form instances
        if DynamicFormClassGroup:
            form_group_instances = []
            # Use the first key to get number of group entries
            if len(post_group) > 0:
                first_key = next(iter(post_group))
                first_value = post_group[first_key]
                for i in range(len(first_value)):
                    # Build individual group instance data
                    data = {k: v[i] for k, v in post_group.items()}
                    files_multi = MultiValueDict()
                    for key, files in none_removed_files_group_dict.items():
                        # Add each non-dummy file individually (assuming one file per group field)
                        if len(files) > i:
                            files_multi.appendlist(key, files[i])
                    group_form = DynamicFormClassGroup(data, files_multi)
                    if not group_form.is_valid():
                        valid_group = False
                    form_group_instances.append(group_form)

        valid_single = form_single.is_valid() if form_single else True

        if valid_single and valid_group:
            content_data_single = {}
            content_data_group_list = []

            # Process single form cleaned data
            if form_single:
                for key, value in form_single.cleaned_data.items():
                    if isinstance(form_single.fields[key], forms.FileField):
                        if value:
                            content_data_single[key] = get_content_value(request, value)
                        else:
                            # Check for existing hidden input if no new file uploaded
                            existing_file = request.POST.get(f"existing_{key}")
                            content_data_single[key] = existing_file if existing_file else None
                    else:
                        content_data_single[key] = get_content_value(request, value)

            # Process group form cleaned data
            if DynamicFormClassGroup:
                for idx, group_form in enumerate(form_group_instances):
                    if group_form.is_valid():
                        content_data_group = {}
                        for key, value in group_form.cleaned_data.items():
                            if isinstance(group_form.fields[key], forms.FileField):
                                if value:
                                    content_data_group[key] = get_content_value(request, value)
                                else:
                                    existing_file = request.POST.get(f"existing_group__{key}")
                                    content_data_group[key] = existing_file if existing_file else None
                            else:
                                content_data_group[key] = get_content_value(request, value)
                        content_data_group_list.append(content_data_group)

            try:
                content, created = ContentData.objects.update_or_create(
                    menu=menu,
                    component=component,
                    lang = language,
                    is_active=True,
                    defaults={
                        "data_single": content_data_single or None,
                        "data_group": content_data_group_list or None,
                    }
                )
                messages.success(request, f"Content updated successfully for {component.component_name}!")
                return redirect('content_data_list', menu_id=menu.id)
            except Exception as e:
                messages.error(request, f"Error saving content: {str(e)}")

        else:
            # Show form errors
            if form_single and not valid_single:
                for field, errors in form_single.errors.items():
                    for error in errors:
                        messages.error(request, f"Single Content - {field}: {error}")
            if DynamicFormClassGroup and not valid_group:
                for idx, group_form in enumerate(form_group_instances):
                    if not group_form.is_valid():
                        for field, errors in group_form.errors.items():
                            for error in errors:
                                messages.error(request, f"Group Content #{idx+1} - {field}: {error}")

    else:
        # GET: populate forms with existing data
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

        # Prepare initial data for single form and fix language field
        if component.component_property_single:
            initial_data = content.data_single.copy() if content.data_single else {}

            # Ensure language field has the ID, not some other format
            if 'language' in initial_data:
                # Assuming content.language is a ForeignKey to Language model
                initial_data['language'] = content.language.id if getattr(content, 'language', None) else None

            DynamicFormSingle = generate_dynamic_form(component.component_property_single)
            form_single = DynamicFormSingle(initial=initial_data)

        # Build and render SINGLE form fields
        if form_single:
            form_html += '<div class="mb-4 p-3 border rounded">'
            form_html += '<h6 class="text-primary">Single Content</h6>'
            for field_name, field in form_single.fields.items():
                field.widget.attrs.update({'class': 'form-control'})
                value = content.data_single.get(field_name)

                if isinstance(field, (forms.FileField, forms.ImageField)):
                    if isinstance(value, str) and value.lower().startswith('none'):
                        value = None

                rendered = field.widget.render(name=field_name, value=value)

                file_preview_html = ""
                if isinstance(field, (forms.FileField, forms.ImageField)) and value:
                    file_url = value if isinstance(value, str) else getattr(value, 'url', None)
                    if file_url:
                        if file_url.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif')):
                            file_preview_html = f'<br><img src="{file_url}" alt="File" style="max-width: 150px; margin-top: 5px;">'
                        else:
                            file_preview_html = f'<br><a href="{file_url}" target="_blank">Current file</a>'
                        # Keep existing file hidden input
                        file_preview_html += f'<input type="hidden" name="existing_{field_name}" value="{file_url}">'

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

                    rendered = field.widget.render(name=array_field_name, value=value)

                    file_preview_html = ""
                    if isinstance(field, (forms.FileField, forms.ImageField)) and value:
                        file_url = value if isinstance(value, str) else getattr(value, 'url', None)
                        if file_url:
                            if file_url.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif')):
                                file_preview_html = f'<br><img src="{file_url}" alt="File" style="max-width: 150px; margin-top: 5px;">'
                            else:
                                file_preview_html = f'<br><a href="{file_url}" target="_blank">Current file</a>'
                            # Hidden input for existing files in groups
                            file_preview_html += f'<input type="hidden" name="existing_{array_field_name}" value="{file_url}">'

                    form_html += f'''
                        <div class="mb-3">
                            <label class="form-label" for="{array_field_name}">{field.label}</label>
                            {rendered}
                            {file_preview_html}
                        </div>
                    '''
                form_html += '</div>'  # end group-wrapper

            form_html += '</div>'  # end groupContentSection

            # Add Group Content button
            form_html += """
                <button type="button" class="btn btn-sm" id="addGroupContentBtn" style="background-color: #003366; color: white">
                    <i class="fas fa-plus-circle me-1"></i>Add Group Content
                </button>
            """
            form_html += '</div>'  # end group content section

            # Empty group form HTML for new group additions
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

