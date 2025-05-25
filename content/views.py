from django.shortcuts import render, redirect, get_object_or_404

from menu.models import Menu
from .models import ContentData
from django.contrib.auth.decorators import login_required

from component.models import ComponentMapping
from content.forms import generate_dynamic_form, ContentDataForm
from django.contrib import messages



@login_required
def add_content_data(request, menu_id, component_id):
    component = ComponentMapping.objects.filter(id=component_id).first()
    menu = Menu.objects.filter(id=menu_id).first()

    if not component:
        messages.error(request, "Component does not exists.")

    if not menu:
        messages.error(request, "Menu does not exists.")

    DynamicFormClass = generate_dynamic_form(component)

    if request.method == "POST":
        form = DynamicFormClass(request.POST, request.FILES)
        if form.is_valid():
            ContentData.objects.create(
                menu = menu,
                component=component,
                data=form.cleaned_data
            )
            return redirect('content_data_list')
        else:
            messages.error(request, "There was an error with your form. Please check the fields and try again.")
    else:
        form = DynamicFormClass()

    context = {"form": form, "component": component, "menu": menu}
    return render(request, "partials/modals/add_content_data.html", context=context)


# @login_required
# def select_menu(request, menu_id):
#     try:
#         menu = Menu.objects.get(id=menu_id)
#         # Redirect to the menu listing page for the selected project
#         return redirect('content_data_list_filter_by_menu', menu_id=menu.id)
#     except Menu.DoesNotExist:
#         # Handle the case where the project does not exist
#         return redirect('menu_list_view')

@login_required
def content_data_list(request, menu_id):
    menu_obj = Menu.objects.filter(id=menu_id).first()
    if not menu_obj:
        messages.error(request, "Menu does not exists.")
    content_qs = ContentData.active_objects.filter(menu=menu_id)
    context = {
        "menu": menu_obj,
        "contents": content_qs
    }
    return render(request, "pageSection/page_content_list.html", context)

# @login_required
# def content_data_list_filter_by_component(request, component_id):
#     component = get_object_or_404(ComponentMapping, id=component_id)
#     content_qs = ContentData.objects.filter(component=component)
#     context = {
#         "contents": content_qs,
#         "component": component
#     }
#     return render(request, "menus/menu_list.html", context)