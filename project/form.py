from django import forms
from external.exclude import exclude_list
from .models import Project, ProjectCategory

class ProjectCategoryForm(forms.ModelForm):
    class Meta:
        model = ProjectCategory
        exclude = exclude_list

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        exclude = exclude_list + ['api_key', 'secret_key']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'full_name': forms.TextInput(attrs={'class': 'form-control'}),
            'domain': forms.TextInput(attrs={'class': 'form-control'}),
            'project_code': forms.TextInput(attrs={'class': 'form-control'}),
            'icon': forms.ClearableFileInput(attrs={'class': 'form-control'})
        }
