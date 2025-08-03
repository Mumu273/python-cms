from django.forms import ModelForm
from external.exclude import exclude_list
from .models import ComponentMapping

class ComponentMappingForm(ModelForm):
    class Meta:
        model = ComponentMapping
        exclude = exclude_list
