from django.forms import ModelForm
from external.exclude import exclude_list
from .models import Project

class ProjectForm(ModelForm):
    class Meta:
        model = Project
        exclude = exclude_list
