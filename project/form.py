from django import forms
from external.exclude import exclude_list
from .models import Project

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        exclude = exclude_list
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'domain': forms.TextInput(attrs={'class': 'form-control'}),
            'project_code': forms.TextInput(attrs={'class': 'form-control'}),
            'icon': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'project_key': forms.TextInput(attrs={'class': 'form-control'}),
        }
