from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import ComponentMapping
from .forms import ComponentMappingForm
from django.contrib import messages
from external.get_component_property import get_component_property

@login_required
def component_mapping_list(request):
    component_mapping_qs = ComponentMapping.objects.all().values()
    context = {
        "component_mapping": list(component_mapping_qs)
    }
    return render(request, 'component/component_mapping.html', context)


@login_required
def add_component_mapping(request):
    if request.method == 'POST':
        form = ComponentMappingForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Component mapping successfully added!")
            return redirect('component_mapping_list')
        else:
            messages.error(request, "There was an error with your form. Please check the fields and try again.")
    return render(request, 'partial/modals/add_component_mapping_modal.html')

