from django.forms import ModelForm
from external.exclude import exclude_list
from .models import Menu

class MenuForm(ModelForm):
    class Meta:
        model = Menu
        exclude = exclude_list
