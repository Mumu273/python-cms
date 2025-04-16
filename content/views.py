from django.shortcuts import render
from .models import ContentData
from django.shortcuts import render, get_object_or_404

from component.models import ComponentMapping
from content.forms import generate_dynamic_form


def add_content_data(request, component_id):
    component = get_object_or_404(ComponentMapping, id=component_id)
    form = generate_dynamic_form(component)

    if request.method == "POST":
        form = generate_dynamic_form(component)(request.POST)
        if form.is_valid():
            ContentData.objects.create(
                component=component,
                data=form.cleaned_data
            )

    return render(request, "partials/modals/add_content_data.html", {"form": form, "component": component})
