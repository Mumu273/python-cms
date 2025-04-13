from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import ComponentMapping
from .forms import ComponentMappingForm
from django.contrib import messages
from external.get_component_property import get_component_property

@login_required
def component_mapping_list(request):
    component_mapping_qs = ComponentMapping.objects.all()
    data_list = []
    data_dict = {}
    for obj in component_mapping_qs:
        data_dict['id'] = obj.id
        data_dict['component_name'] = obj.component_name
        data_dict['component_property'] = get_component_property(obj.component_properties)
        data_list.append(data_dict)
    context = {
        "component_mapping": data_list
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
            messages.error(request, "There    was an error with your form. Please check the fields and try again.")
    return render(request, 'partial/modals/add_component_mapping_modal.html')

