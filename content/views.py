from django.shortcuts import render, redirect, get_object_or_404
from .models import ContentData

from component.models import ComponentMapping
from content.forms import generate_dynamic_form, ContentDataForm
from django.contrib import messages




def add_content_data(request, component_id):
    component = get_object_or_404(ComponentMapping, id=component_id)
    DynamicFormClass = generate_dynamic_form(component)

    if request.method == "POST":
        form = DynamicFormClass(request.POST, request.FILES)
        if form.is_valid():
            ContentData.objects.create(
                component=component,
                data=form.cleaned_data
            )
            return redirect('content_data_list')
        else:
            messages.error(request, "There was an error with your form. Please check the fields and try again.")
    else:
        form = DynamicFormClass()

    return render(request, "partials/modals/add_content_data.html", {"form": form, "component": component})



def content_data_list(request, component_id):
    component = get_object_or_404(ComponentMapping, id=component_id)
    content_qs = ContentData.objects.filter(component=component)
    context = {
        "contents": content_qs,
        "component": component
    }
    return render(request, "menus/menu_list.html", context)